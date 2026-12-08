import { CheckCircle2, Clock3, Workflow } from 'lucide-react';
import type { Analysis } from '../types';

interface ExecutionEvent {
  agent: string;
  stage: string;
  completed_at: string;
  duration_seconds: number;
  output: Record<string, unknown>;
}
const agents = [
  {name: 'Analista de Requisitos', stage: 'ANALISANDO', input: 'Descrição original e orientações adicionais', output: 'Necessidades, ambiguidades e perguntas', key: 'interpretation'},
  {name: 'Engenheiro de Requisitos', stage: 'ESTRUTURANDO', input: 'Resultado do Analista de Requisitos', output: 'Requisitos estruturados com referências à origem', key: 'specification'},
  {name: 'Analista QA', stage: 'GERANDO_QA', input: 'Resultados do Analista e do Engenheiro', output: 'Critérios de aceitação e cenários de teste', key: 'quality'},
];

export default function CrewProcessing({analysis}: {analysis: Analysis}) {
  const events = (analysis.metrics.execution || []) as ExecutionEvent[];
  const timings = (analysis.metrics.stage_seconds || {}) as Record<string, number>;
  const currentIndex = agents.findIndex(a => a.stage === analysis.stage);
  return <div className="crew-processing">
    <h2><Workflow size={21}/> Como o CrewAI processou esta análise</h2>
    <p>Fluxo sequencial: cada agente recebe o resultado das tarefas anteriores. As conclusões abaixo são as saídas estruturadas das tarefas.</p>
    <div className="notice">Modelo: {String(analysis.metrics.model || 'Disponível após a primeira etapa')} · Orquestração: CrewAI · Processo sequencial</div>
    {agents.map((agent, index) => {
      const event = events.find(e => e.stage === agent.stage);
      const completed = Boolean(event || analysis.result || (analysis.status === 'PROCESSANDO' && currentIndex > index));
      const running = analysis.status === 'PROCESSANDO' && analysis.stage === agent.stage;
      const interrupted = analysis.status === 'FALHA' && !completed;
      const state = completed ? 'Concluído' : running ? 'Em execução' : interrupted ? 'Sem conclusão registrada' : 'Aguardando';
      const duration = event?.duration_seconds ?? timings[agent.stage];
      const output = event?.output ?? (analysis.result ? analysis.result[agent.key as keyof typeof analysis.result] : null);
      return <article key={agent.stage}>
        <div className="item-head"><span className="code">0{index + 1}</span><h3>{agent.name}</h3><span className={'badge ' + (completed ? 'aprovada' : running ? 'processando' : '')}>{completed ? <CheckCircle2 size={13}/> : <Clock3 size={13}/>} {state}</span></div>
        <p><b>Recebe:</b> {agent.input}<br/><b>Entrega:</b> {agent.output}</p>
        <small>Duração registrada: {duration === undefined ? 'indisponível' : `${duration} s`}{event && ` · Concluído em ${new Date(event.completed_at).toLocaleString('pt-BR')}`}</small>
        {index === 0 && <details><summary>Ver entrada do projeto</summary><blockquote>{analysis.description}</blockquote>{analysis.guidance && <blockquote>{analysis.guidance}</blockquote>}</details>}
        {output && <details><summary>Ver resultado desta tarefa</summary><pre>{JSON.stringify(output, null, 2)}</pre></details>}
      </article>;
    })}
    <article><h3>04 · Validação e revisão humana</h3><p>{analysis.result ? 'O backend validou a estrutura, as referências e a cobertura de testes. A decisão humana é registrada separadamente.' : analysis.status === 'FALHA' ? 'A execução falhou antes de disponibilizar um resultado validado para revisão.' : 'Após os agentes, o backend valida e consolida os resultados antes de disponibilizá-los para revisão.'}</p></article>
    {!events.length && analysis.result && <p>Esta análise não possui o registro detalhado de execução. Os resultados e tempos disponíveis foram recuperados do histórico; os horários de conclusão por tarefa não foram registrados.</p>}
    <p>Tokens são contabilizados para a execução inteira na aba Métricas. Esta seção exibe o contexto e os resultados das tarefas, sem registrar raciocínio interno do modelo.</p>
  </div>;
}
