export const labels:Record<string,string>={PROCESSANDO:'Em processamento',AGUARDANDO_REVISAO:'Aguardando revisão',APROVADA:'Aprovada',REJEITADA:'Rejeitada',FALHA:'Falha'};
export default function Status({value}:{value:string}){return <span className={'badge '+value.toLowerCase()}><i/>{labels[value]||value}</span>}
