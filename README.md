# ReqAI — Engenharia de requisitos com IA agêntica

MVP acadêmico do curso de Análise e Desenvolvimento de Sistemas do IFSP — Campus Pirituba. Baseado no trabalho **Da Assistência à Autonomia: IA Agêntica na Engenharia de Software e os Desafios da Formação Profissional**, que discute Cursor e CrewAI. O desenvolvimento com Codex exemplifica assistência de IA; o processamento da aplicação demonstra agentes especializados coordenados.

O ReqAI transforma descrições informais em necessidades rastreáveis, requisitos e cenários de teste. Todas as execuções bem-sucedidas aguardam uma decisão humana. Não há autenticação nem aprovação automática.

## Tecnologias e organização

- Backend: Python, FastAPI, CrewAI, Groq pelo endpoint compatível com OpenAI, Pydantic, SQLAlchemy e SQLite.
- Frontend: React, TypeScript, Vite, Tailwind CSS 4 e Lucide React.
- Testes: Pytest e TestClient com integração externa substituída apenas nos testes.

```text
backend/app/
  api/          endpoints e códigos HTTP
  agents/       agentes, prompts e tarefas CrewAI
  core/         configuração de ambiente
  database/     engine e sessões SQLAlchemy
  models/       persistência
  schemas/      contratos e validações de rastreabilidade
  services/     execução, isolamento e estados
backend/tests/ testes determinísticos e integração optativa
frontend/src/
  components/   apresentação de status
  pages/        dashboard, formulário, histórico e detalhes
  services/     cliente HTTP
  types/        contratos TypeScript
examples/       entradas de demonstração
```

## Agentes e fluxo

Configuração econômica padrão: GPT-OSS 20B, esforço de raciocínio baixo, limite de 2.500 tokens por resposta e instrução para até 4 requisitos, com um critério e um cenário por requisito testável. O limite de itens é uma orientação ao modelo; textos longos continuam consumindo mais tokens de entrada. As métricas registram o consumo observado. Os agentes usam uma iteração e não repetem automaticamente uma tarefa com falha.

1. **Analista de Requisitos:** interpreta o texto, extrai necessidades N001 com citações literais, detecta ambiguidades, lacunas, perguntas e contradições.
2. **Engenheiro de Requisitos:** produz RF001/RNF001, prioridade sugerida, origem e dependências de esclarecimento. Informação ausente permanece pendente.
3. **Analista QA:** produz CA001 e CT001 ligados aos requisitos; registra inconsistências e requisitos sem informação suficiente para testar.

Uma única Crew executa três Tasks em `Process.sequential`, com contexto das tarefas anteriores e `output_pydantic`. O backend valida identificadores únicos, referências, cobertura QA e a presença literal das citações na entrada. Agentes sem ferramentas, execução de código, delegação ou memória. Não existe resposta simulada em produção.

O POST persiste a análise e devolve HTTP 202. Uma BackgroundTask supervisiona um processo filho, no qual o CrewAI é executado. Callbacks registram etapas reais no SQLite. O processo é encerrado ao atingir o limite global. O frontend consulta o backend a cada 2,5 segundos.

A aba **Processamento CrewAI** mostra a sequência dos agentes, o contexto recebido por cada um, sua saída estruturada, duração e horário de conclusão. Novas execuções persistem esses registros à medida que as tarefas terminam, inclusive quando uma etapa posterior falha. Análises antigas exibem os resultados e tempos existentes, indicando a ausência dos registros detalhados. A interface não mostra raciocínio interno nem inventa métricas por agente.

## Executar no Windows PowerShell

Recomendado: **Python 3.13** (validado com 3.13.2) e Node **22.12+** (validado com 22.14). CrewAI exige Python >=3.10 e <3.14; use 3.11–3.13 para este projeto. As dependências completas do CrewAI são grandes mesmo sem uso de suas ferramentas.

Na raiz do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r backend\requirements.lock.txt
Copy-Item backend\.env.example backend\.env
notepad backend\.env
```

Obtenha uma chave no [console Groq](https://console.groq.com/keys) e preencha **somente** `backend/.env`:

```dotenv
GROQ_API_KEY=sua_chave
GROQ_MODEL=groq/openai/gpt-oss-20b
DATABASE_URL=sqlite:///./reqai.db
REQUEST_TIMEOUT=90
ANALYSIS_TIMEOUT=600
```

Nunca use `VITE_GROQ_API_KEY` ou cole a chave em descrições. O modelo é configurável; consulte a [lista de modelos Groq](https://console.groq.com/docs/models) caso sua conta não permita o modelo padrão. Sem chave a interface funciona e informa a configuração pendente; execuções diretas pela API falham com mensagem segura.

Terminal 1, backend:

```powershell
Set-Location .\backend
..\.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Terminal 2, frontend:

```powershell
Set-Location .\frontend
npm ci
npm run dev
```

Abra [ReqAI](http://127.0.0.1:5173). A API está em [Swagger](http://127.0.0.1:8000/docs). O Vite encaminha `/api` à porta 8000. Execute o backend a partir de `backend` para carregar seu `.env` e manter o banco no local esperado. Para desenvolvimento com alterações de código, pode usar `--reload`, sabendo que reiniciar interrompe execuções.

`requirements.lock.txt` registra o ambiente efetivamente instalado em Windows/Python 3.13. `requirements.txt` declara as dependências diretas; em outro sistema use esse arquivo se algum pacote específico da plataforma no lock não for compatível.

## Uso e revisão humana

No dashboard, escolha **Nova análise**, preencha nome e descrição e inicie. Existem três exemplos no formulário e em `examples/entradas.json`.

Exemplo: “Quero um sistema onde os pacientes possam agendar e cancelar consultas. Os médicos devem visualizar suas agendas e os pacientes precisam receber notificações.”

A análise deve questionar, por exemplo, prazos de cancelamento e canais de notificação. A identificação concreta depende do modelo. Confira as abas de origem, ambiguidades, requisitos, critérios, testes e métricas.

Estados: `PROCESSANDO → AGUARDANDO_REVISAO → APROVADA | REJEITADA`; uma falha resulta em `FALHA`. Apenas `AGUARDANDO_REVISAO` aceita uma decisão, registrada com data e observações. A atualização condicional no banco impede decisões repetidas. “Confirmado” no requisito significa explícito na fonte, não aprovação humana. É possível aprovar com pendências: a decisão humana e as pendências continuam visíveis.

**Solicitar ajustes** cria uma nova análise com vínculo à anterior e orientações acumuladas, preservando resultados e decisões anteriores. A nova análise requer revisão própria. O histórico mantém análises e métricas entre reinicializações. Exportação JSON ou Markdown está disponível para análises aprovadas ou aguardando revisão.

## API

| Método | Caminho | Finalidade |
|---|---|---|
| GET | `/api/health` | Saúde, modo real e existência da configuração |
| POST | `/api/analyses` | Criar análise: `project_name`, `description`; HTTP 202 |
| GET | `/api/analyses` | Histórico e contagens, sem resultados extensos |
| GET | `/api/analyses/{id}` | Detalhes, resultado, etapas e métricas |
| POST | `/api/analyses/{id}/review` | `decision`: APROVADA/REJEITADA, `notes` opcional |
| POST | `/api/analyses/{id}/retry` | Nova versão: `guidance` obrigatório |
| GET | `/api/analyses/{id}/export` | JSON; `?format=markdown` para Markdown |

## Testes e build

```powershell
Set-Location .\backend
..\.venv\Scripts\python -m pytest -q
Set-Location ..\frontend
npm run build
```

Os testes cobrem schemas, criação, histórico, transições, decisões, repetição de revisão, referências, cobertura QA, saídas inválidas, falha do provedor com ocultação de segredos, retry, exportação, recuperação após reinício e tentativas de instruções maliciosas. Esses testes substituem o runner e não avaliam resistência semântica real de um LLM.

Teste externo separado, requer chave válida e consome tokens:

```powershell
Set-Location .\backend
$env:RUN_GROQ_INTEGRATION = '1'
..\.venv\Scripts\python -m pytest -m integration -v
Remove-Item Env:RUN_GROQ_INTEGRATION
```

A opção adicional evita consumo acidental quando apenas uma chave está configurada. A chave é lida do ambiente ou de `backend/.env`. O teste não passa se o provedor retornar erro.

## Segurança, indicadores e limitações

- Entrada limitada a 20.000 caracteres; nome a 120; orientações por execução a 5.000 e acumuladas a 10.000. Strings vazias e campos extras são rejeitados.
- Textos são tratados como dados não confiáveis, com instruções fixas e sem ferramentas. **Prompts não garantem proteção contra prompt injection**. Validações e decisão humana são barreiras independentes, mas não demonstram que os requisitos estejam semanticamente corretos.
- Não há chave no frontend. Erros externos não são persistidos literalmente, evitando gravar credenciais e detalhes do provedor. A descrição pode conter dados sensíveis: use dados fictícios nas demonstrações.
- Tempo total e tempos por etapa são medidos; incluem espera, tentativas e conversões do SDK. Tokens só aparecem se o CrewAI os fornecer e são reportados pelo SDK, não uma auditoria da cobrança. Custo permanece nulo, pois não há tabela de preços validada. Telemetria é desabilitada e o mapa remoto de custos LiteLLM não é baixado.
- Timeout padrão por chamada: 90 s; global: 600 s. Limites de requisições, modelo descontinuado ou indisponibilidade da Groq podem causar falha. Não há fallback mock.
- Solução local, **um único processo servidor**: não use `--workers` múltiplos. Não há fila distribuída nem retomada. Ao iniciar, análises que ficaram PROCESSANDO são marcadas FALHA; solicite nova execução. Uma interrupção abrupta pode deixar um processo filho transitório até seu término/limite. Para desligar durante uma execução, aguarde a conclusão sempre que possível.
- BackgroundTasks não oferece durabilidade nem limite de concorrência de uma fila de produção. Use poucas análises simultâneas; a listagem carrega todo o histórico. SQLite e processamento local não são indicados para carga elevada.
- Resultados completos são armazenados em JSON; não há migrações de banco neste MVP. Identificadores são estáveis dentro de cada análise, mas uma nova execução pode gerar outros identificadores.
- Sem autenticação, controle de acesso ou proteção para implantação pública. Serviços limitados a loopback e CORS local. O build do frontend precisa de um servidor que encaminhe `/api`; `vite preview` isolado não substitui essa configuração.

Evoluções possíveis: limite de concorrência, fila durável, paginação, migrações, edição humana de requisitos, comparações entre versões, avaliação semântica com corpus anotado e autenticação para uso compartilhado.

## Entrega para avaliação

| Artefato | Conteúdo |
| --- | --- |
| [Relatório técnico](Relatorio_Tecnico_ReqAI.md) | Problema, arquitetura, metodologia, resultados, discussão e conclusões |
| [Protocolo](avaliacao/PROTOCOLO.md) | Critérios, privacidade e procedimento de avaliação |
| [Corpus sintético](avaliacao/casos.json) | Entradas, necessidades esperadas e verificações manuais |
| [Métricas consolidadas](avaliacao/metricas.csv) | Qualidade, duração, tokens e estados observados |
| [Evidência histórica](avaliacao/evidencias-2026-11-18.json) | Saídas reais para duas entradas fictícias e uma tentativa com falha |

Os comandos dos terminais partem da raiz do projeto. Com o backend ativo, execute a avaliação em outro terminal a partir da raiz:

```powershell
.\.venv\Scripts\python avaliacao\executar.py --saida avaliacao\nova-rodada.json
```

## Referências de integração consultadas

- [CrewAI: LLMs e Groq](https://docs.crewai.com/en/concepts/llms)
- [CrewAI: Tasks e saídas Pydantic](https://docs.crewai.com/en/concepts/tasks)
- [Groq: modelos disponíveis](https://console.groq.com/docs/models)
- [Vite: requisitos e configuração](https://vite.dev/guide/)
- [Tailwind CSS com Vite](https://tailwindcss.com/docs/installation/using-vite)
