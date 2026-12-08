import json
from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy import select, update
from app.database.session import Session
from app.models.analysis import Analysis, serialize, now
from app.schemas.analysis import CreateAnalysis, Retry, Review
from app.services.execution import supervise
from app.core.config import settings

router = APIRouter(prefix='/api')

def get(db, id):
    row = db.get(Analysis, id)
    if not row:
        raise HTTPException(404, 'Análise não encontrada')
    return row

@router.get('/health')
def health():
    return {'status': 'ok', 'provider': 'Groq', 'configured': bool(settings.groq_api_key), 'mode': 'real'}

@router.post('/analyses', status_code=202)
def create(data: CreateAnalysis, tasks: BackgroundTasks):
    with Session.begin() as db:
        row = Analysis(**data.model_dump())
        db.add(row)
        db.flush()
        result = serialize(row)
    tasks.add_task(supervise, result['id'])
    return result

@router.get('/analyses')
def history():
    with Session() as db:
        rows = db.scalars(select(Analysis).order_by(Analysis.created_at.desc())).all()
        return [{k: v for k, v in serialize(a).items() if k not in ('result', 'description', 'guidance')} for a in rows]

@router.get('/analyses/{id}')
def detail(id: str):
    with Session() as db:
        return serialize(get(db, id))

@router.post('/analyses/{id}/review')
def review(id: str, data: Review):
    with Session.begin() as db:
        get(db, id)
        changed = db.execute(update(Analysis).where(Analysis.id == id, Analysis.status == 'AGUARDANDO_REVISAO').values(
            status=data.decision, review_notes=data.notes, reviewed_at=now()))
        if changed.rowcount != 1:
            raise HTTPException(409, 'Somente análises aguardando revisão podem receber uma decisão.')
        db.expire_all()
        return serialize(get(db, id))

@router.post('/analyses/{id}/retry', status_code=202)
def retry(id: str, data: Retry, tasks: BackgroundTasks):
    with Session.begin() as db:
        previous = get(db, id)
        if previous.status == 'PROCESSANDO':
            raise HTTPException(409, 'Aguarde o término da execução atual.')
        guidance = '\n'.join(filter(None, [previous.guidance, data.guidance]))
        if len(guidance) > 10000:
            raise HTTPException(422, 'Limite acumulado de orientações excedido.')
        row = Analysis(project_name=previous.project_name, description=previous.description,
                       guidance=guidance, parent_id=previous.id)
        db.add(row)
        db.flush()
        result = serialize(row)
    tasks.add_task(supervise, result['id'])
    return result

@router.get('/analyses/{id}/export')
def export(id: str, format: str = Query('json', pattern='^(json|markdown)$')):
    with Session() as db:
        row = get(db, id)
        if row.status not in ('APROVADA', 'AGUARDANDO_REVISAO') or not row.result:
            raise HTTPException(409, 'Exporte uma análise aprovada ou aguardando revisão.')
        data = serialize(row)
    if format == 'json':
        content, media, extension = json.dumps(data, ensure_ascii=False, indent=2), 'application/json', 'json'
    else:
        r = data['result']
        lines = ['# ' + data['project_name'], '', 'Status: ' + data['status'],
                 'Criada em: ' + data['created_at'], 'Revisada em: ' + str(data['reviewed_at']),
                 'Observações: ' + data['review_notes'], '', '## Descrição original', data['description'],
                 '## Orientações', data['guidance'], '## Resumo', r['interpretation']['summary']]
        for title, key in [('Necessidades', 'needs'), ('Ambiguidades', 'ambiguities'), ('Perguntas', 'questions'), ('Contradições', 'contradictions')]:
            lines += ['## ' + title] + [('- ' + (json.dumps(x, ensure_ascii=False) if isinstance(x, dict) else x)) for x in r['interpretation'][key]]
        for title, items in [('Requisitos', r['specification']['requirements']), ('Critérios de aceitação', r['quality']['criteria']), ('Casos de teste', r['quality']['test_cases'])]:
            lines += ['## ' + title] + ['- ' + json.dumps(x, ensure_ascii=False) for x in items]
        lines += ['## Limitações QA', json.dumps(r['quality']['untestable_requirement_ids'], ensure_ascii=False), json.dumps(r['quality']['inconsistencies'], ensure_ascii=False), '## Métricas', json.dumps(data['metrics'], ensure_ascii=False)]
        content, media, extension = '\n\n'.join(lines), 'text/markdown', 'md'
    return Response(content, media_type=media, headers={'Content-Disposition': f'attachment; filename="reqai-{id}.{extension}"'})
