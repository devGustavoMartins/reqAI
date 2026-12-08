import multiprocessing
import time
from pydantic import ValidationError
from app.core.config import settings
from app.database.session import Session
from app.models.analysis import Analysis
from app.schemas.analysis import Result
from app.agents.crew import run_crew

def integration_error(exc):
    """Map provider failures to fixed messages; never expose their raw payload."""
    status = getattr(exc, 'status_code', None)
    kind = type(exc).__name__.lower()
    if status == 401 or 'authentication' in kind:
        return 'A Groq recusou a chave de API. Verifique GROQ_API_KEY no backend/.env.'
    if status == 403 or 'permission' in kind:
        return 'A conta Groq não tem permissão para usar este recurso ou modelo.'
    if status == 404 or 'notfound' in kind:
        return 'Modelo indisponível para esta conta Groq. Altere GROQ_MODEL no backend/.env e reinicie o backend.'
    if status == 429 or 'ratelimit' in kind:
        return 'Limite de uso da Groq atingido. Aguarde e verifique a cota da sua conta antes de tentar novamente.'
    if 'timeout' in kind:
        return 'A Groq não respondeu dentro do prazo. Tente novamente.'
    if 'connection' in kind:
        return 'Não foi possível conectar à Groq. Verifique sua conexão de internet.'
    return 'Falha na integração com Groq/CrewAI. Verifique a chave, o modelo e os limites do provedor.'

def update(analysis_id, **values):
    with Session.begin() as db:
        row = db.get(Analysis, analysis_id)
        if row and row.status == 'PROCESSANDO':
            for key, value in values.items():
                setattr(row, key, value)

def execute(analysis_id, runner=run_crew):
    start = time.monotonic()
    try:
        with Session() as db:
            row = db.get(Analysis, analysis_id)
            description, guidance = row.description, row.guidance
        def progress(stage, metrics=None):
            values = {'stage': stage}
            if metrics is not None:
                values['metrics'] = metrics
            update(analysis_id, **values)
        result, metrics = runner(description, guidance, progress)
        consolidation_start = time.monotonic()
        result = Result.model_validate(result)
        source = description + '\n' + guidance
        if any(n.source_quote not in source for n in result.interpretation.needs):
            raise ValueError('Citação de origem ausente no texto')
        metrics.setdefault('stage_seconds', {})['CONSOLIDANDO'] = round(time.monotonic() - consolidation_start, 3)
        metrics.update(requirements=len(result.specification.requirements),
                       ambiguities=len(result.interpretation.ambiguities),
                       criteria=len(result.quality.criteria), test_cases=len(result.quality.test_cases))
        update(analysis_id, result=result.model_dump(), metrics=metrics,
               duration_seconds=round(time.monotonic() - start, 3),
               status='AGUARDANDO_REVISAO', stage='CONCLUIDA')
    except Exception as exc:
        # Never persist provider exceptions: they may include request contents or credentials.
        if isinstance(exc, (ValidationError, ValueError)):
            message = 'A saída dos agentes é inválida ou contém referências inconsistentes.'
        elif str(exc) == 'GROQ_NOT_CONFIGURED':
            message = 'Configure GROQ_API_KEY no backend/.env para executar os agentes.'
        else:
            message = integration_error(exc)
        update(analysis_id, status='FALHA', stage='FALHA', error=message,
               duration_seconds=round(time.monotonic() - start, 3))

def supervise(analysis_id):
    # A child process makes the overall timeout enforceable, including hung SDK calls.
    process = multiprocessing.get_context('spawn').Process(target=execute, args=(analysis_id,))
    process.start()
    process.join(settings.analysis_timeout)
    if process.is_alive():
        process.terminate()
        process.join(5)
        if process.is_alive():
            process.kill()
            process.join()
        update(analysis_id, status='FALHA', stage='FALHA', error='Tempo limite da análise excedido.', duration_seconds=float(settings.analysis_timeout))
    else:
        update(analysis_id, status='FALHA', stage='FALHA', error='O processo de análise foi interrompido inesperadamente.')
