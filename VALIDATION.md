# Verificação da entrega

Atualização econômica: GPT-OSS 20B com raciocínio baixo, respostas de até 2.500 tokens e escopo resumido. Suíte com integração real habilitada: 30 testes aprovados em 9,09 s (duração da suíte, não uma comparação controlada do processamento).

Ambiente: Windows, Python 3.13.2, Node 22.14.0.

- Dependências Python instaladas e `pip check` sem conflitos.
- Build TypeScript/Vite executado com sucesso.
- Suíte final: **25 testes aprovados e 1 integração externa ignorada**, executada com `python -m pytest -q`.
- Interface aberta no navegador: dashboard carregou os dados reais da API, exibiu ausência da chave Groq e apresentou corretamente o formulário e exemplos. Início desabilitado enquanto não configurado.
- Integração externa validada com credencial configurada: os três agentes concluíram com `groq/openai/gpt-oss-120b`. Teste de integração real: 1 aprovado.
- Após a correção do modelo e do adaptador de saídas estruturadas: regressão com 29 testes aprovados e 1 integração optativa ignorada.
- Verificação final com `RUN_GROQ_INTEGRATION=1`: **30 testes aprovados**, incluindo execução real completa dos três agentes. Backend reiniciado com a correção e saúde verificada pela interface.
- Os testes determinísticos substituem a execução externa. O teste de contrato instancia agentes/tarefas/Crew reais e substitui somente `kickoff`, sem chamadas ao provedor.
- A biblioteca Starlette instalada emite aviso de depreciação do transporte httpx de TestClient; os testes continuam compatíveis. Revisar o transporte ao atualizar dependências.

Consulte README.md para os comandos reproduzíveis e as limitações.
