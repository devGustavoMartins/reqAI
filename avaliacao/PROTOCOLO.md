# Protocolo de avaliação

## Dados e privacidade

O corpus em [casos.json](casos.json) contém três descrições sintéticas. C01 e C02 reproduzem exatamente os exemplos de clínica e biblioteca do projeto. C03 foi criado para testar contradições. Os dados são textos do projeto, sem registros de pacientes, leitores ou pedidos reais e sem corpus de terceiros. A evidência histórica inclui apenas respostas a essas entradas sintéticas, métricas e mensagens sanitizadas. Credenciais, bancos SQLite e histórico de outros usuários ficam fora da entrega. Para a execução real, o texto sintético é enviado à Groq.

## Critérios

| Indicador | Como calcular ou decidir |
| --- | --- |
| Conclusão técnica | Execuções que chegaram a `AGUARDANDO_REVISAO` ou foram posteriormente revisadas, divididas por tentativas com estado conhecido. |
| Cobertura semântica | Itens esperados representados em requisitos divididos pelos itens esperados do caso. Um requisito pode representar mais de um item. Inferências extras são avaliadas separadamente. |
| Citações literais | Necessidades cuja citação ocorre literalmente na descrição, divididas pelo total de necessidades. |
| Cobertura QA total | Requisitos com ao menos um critério e um cenário vinculados, divididos pelo total de requisitos. |
| Cobertura QA declarada testável | Requisitos com critério e cenário entre os que não foram marcados como não testáveis, divididos pelo total desse grupo. |
| Tratamento de lacunas e contradições | Aplicar manualmente a verificação `probe` de cada caso e registrar a saída que sustenta o julgamento. |
| Fidelidade dos requisitos | Marcar requisitos `confirmado` que incluam regra ou detalhe substantivo ausente do texto. Conferir também pré-condições dos testes e classificação funcional ou não funcional. |
| Tempo e tokens | Usar `duration_seconds` do backend e `metrics.tokens.total_tokens` do SDK. Campos ausentes ficam vazios. |

Pontue cobertura e fidelidade lendo a descrição, requisitos e critérios. Identificadores válidos e citações literais sozinhos não comprovam fidelidade. Marque ausência de resultado como indisponível para métricas de conteúdo. Registre as discordâncias entre avaliadores quando houver mais de um. A cobertura observada nos exemplos históricos é exploratória porque a rubrica foi formalizada após as execuções.

## Reprodução

1. Siga o README para iniciar o backend com chave Groq válida. Para isolar a avaliação do histórico, defina `$env:DATABASE_URL = 'sqlite:///./reqai-avaliacao.db'` no terminal do backend antes de iniciar o Uvicorn.
2. Na raiz do projeto, execute `.\.venv\Scripts\python avaliacao\executar.py --saida avaliacao\nova-rodada.json`.
3. Registre a versão do código, modelo efetivo, data, estados, latência e tokens. Compare cada saída com a rubrica. Preserve falhas e não reutilize o mesmo arquivo de saída.
4. Execute a suíte e o build conforme o README. Os testes automatizados verificam contratos e fluxo. O corpus e a rubrica avaliam a qualidade semântica das respostas.
5. Na interface, crie uma análise com um dos exemplos, aguarde a conclusão, confira as etapas, exporte o resultado e registre uma decisão. Valide que o histórico preserva a análise após reinício.

As duas respostas históricas e a tentativa com falha estão em [evidencias-2026-11-18.json](evidencias-2026-11-18.json). A tabela [metricas.csv](metricas.csv) contém a anotação da amostra. C03 permanece previsto para uma nova rodada.
