# ReqAI — Relatório técnico de entrega

**IFSP Campus Pirituba · Análise e Desenvolvimento de Sistemas**  
**8 de dezembro de 2026**

## 1. Problema e objetivo

Descrições informais de software misturam funcionalidades, expectativas e decisões ainda em aberto. Ao transformar esse texto em uma especificação, a equipe pode perder a origem de cada regra ou passar a tratar uma hipótese como decisão do solicitante. O ReqAI é um MVP local que transforma descrições em necessidades, requisitos, critérios de aceitação e cenários de teste. Cada análise concluída aguarda revisão humana e pode receber uma nova versão com orientações adicionais.

## 2. Arquitetura e implementação

O frontend em React e TypeScript envia a descrição à API FastAPI. O backend persiste o pedido em SQLite, responde com HTTP 202 e supervisiona a execução em um processo filho. A interface consulta o estado da análise a cada 2,5 segundos e exibe as etapas concluídas. A persistência mantém resultados e decisões disponíveis para consulta e exportação em JSON ou Markdown.

O CrewAI executa três agentes sequenciais com LLM da Groq. O **Analista de Requisitos** identifica necessidades, citações literais e lacunas. O **Engenheiro de Requisitos** especifica requisitos funcionais e não funcionais ligados às necessidades. O **Analista QA** vincula critérios e cenários Dado/Quando/Então e marca requisitos sem informação suficiente para validar. O backend usa Pydantic para verificar estrutura, referências, duplicidade e cobertura QA, além de conferir a ocorrência literal das citações. A configuração padrão da aplicação usa GPT-OSS 20B com esforço de raciocínio baixo.

## 3. Metodologia

A avaliação usa testes automatizados de validação de entradas, fluxo de revisão, persistência, exportação, timeout, erros do provedor e validade das saídas, com um teste optativo da integração CrewAI/Groq. A avaliação de conteúdo examina dois exemplos sintéticos já executados e fixa um terceiro caso de contradição para a próxima rodada. O corpus, a rubrica, as saídas originais selecionadas e o procedimento de reprodução estão em `avaliacao/`.

Para a cobertura semântica, cada função esperada conta uma vez quando aparece na especificação. A fidelidade avalia separadamente detalhes ausentes que receberam status de confirmado. A cobertura QA total é a proporção de requisitos que têm critério e cenário vinculados. A cobertura entre os declarados testáveis usa esse grupo como denominador. Os tokens vêm do SDK. A duração vem do backend e inclui processamento da integração. Os dados foram produzidos para demonstração e não contêm registros reais.

## 4. Resultados

As tentativas históricas foram registradas em 18 de novembro de 2026. A tentativa sem resultado traz uma mensagem genérica de falha de integração e o histórico não identifica o modelo dessa execução.

| Cenário e tentativa | Modelo registrado | Estado final | Tempo | Tokens | Requisitos | Com critério e cenário |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Clínica, tentativa 1 | Indisponível | Falha | 9,320 s | — | — | — |
| Clínica, tentativa 2 | GPT-OSS 120B | Aguardando revisão | 32,645 s | 25.641 | 6 | 3 de 6 |
| Biblioteca | GPT-OSS 20B | Aprovada | 8,049 s | 17.688 | 4 | 2 de 4 |
| Portal com regras contraditórias | — | Caso preparado | — | — | — | — |

Nas três tentativas históricas conhecidas, **duas concluíram o processamento**. Nas duas saídas analisáveis, **8 de 8 itens esperados** foram representados e **8 de 8 citações** ocorreram literalmente na entrada. **5 de 10 requisitos** receberam critério e cenário. Entre os cinco declarados testáveis, a cobertura foi de **5 de 5**. **Dois dos cinco requisitos marcados como confirmados** incluíram detalhes ausentes da descrição, ambos no caso Biblioteca. O custo permanece indisponível.

O build TypeScript/Vite e oito testes de entrada e tratamento de erros passaram nesta preparação. O registro histórico do projeto documenta 30 testes aprovados com a integração Groq habilitada. A reexecução da suíte completa não concluiu neste ambiente, e a chamada local de avaliação pela rede foi bloqueada com WinError 10013. As métricas de conteúdo acima foram calculadas a partir do histórico, com a rubrica formalizada depois das execuções.

## 5. Discussão

**Acerto.** O caso Clínica recuperou agendamento, cancelamento, agenda médica e notificação de pacientes. Foi possível rastrear cada necessidade ao trecho de origem. O modelo levantou o canal da notificação como dúvida e preservou essa pendência no requisito.

**Erro.** No caso Biblioteca, a descrição pediu cadastro de livros sem definir campos. O modelo marcou como confirmados título, autor, ISBN e quantidade, e repetiu isso no cenário de teste. Também confirmou o registro de datas no empréstimo sem que a entrada o explicitasse. O aviso de atraso foi classificado como não funcional embora descreva comportamento do sistema.

**Limitação.** No caso Clínica, o modelo acrescentou autenticação e uma meta vaga de tempo de notificação como pendências. A validação estrutural aceitou a saída porque os vínculos existiam. A amostra tem entradas e configurações diferentes, sem repetições controladas. As durações e o consumo de tokens são observações individuais. O caso de contradição segue sem medição real nesta entrega.

## 6. Dificuldades e ajustes planejados

| Dificuldade observada | Ajuste planejado e verificação |
| --- | --- |
| Falhas do provedor e de saídas estruturadas durante o desenvolvimento. | Manter o teste optativo com modelo registrado e executar nova rodada em ambiente com conectividade. Registrar estado e motivo sanitizado de cada falha. |
| Requisitos confirmados com detalhes não sustentados pela fonte. | Separar hipóteses no prompt de especificação e verificar com o corpus se os requisitos confirmados mantêm apenas regras explícitas. |
| Cobertura QA parcial e cenários com pré-condições inferidas. | Anotar quais requisitos seriam testáveis por avaliação humana e auditar critérios e cenários quanto a premissas introduzidas. |
| Amostra pequena e ausência de comparação controlada. | Executar C01 a C03 com o mesmo modelo e configuração, repetir cada caso e registrar variação de sucesso, tempo e tokens. |
| Execução local com um processo de servidor, SQLite e sem autenticação. | Para futura utilização compartilhada, avaliar autenticação, fila durável, controle de concorrência e retenção de dados. |

## 7. Conclusão

O protótipo demonstra um fluxo integrado de engenharia de requisitos com rastreabilidade, geração de cenários e revisão humana. A amostra mostrou boa recuperação das funções pedidas e revelou que vínculos válidos podem coexistir com inferências indevidas. A aprovação humana permanece necessária para confirmar as regras antes de usar os artefatos como especificação. A próxima rodada deve medir fidelidade e estabilidade com o corpus revisado e critérios definidos previamente.
