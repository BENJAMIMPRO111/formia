# Formia · V1.1

Estúdio local de automação e assistente comercial, open source (MIT), Windows primeiro.

## Instalação inicial

1. Instale [Python 3.12 (64 bits)](https://www.python.org/downloads/) com o launcher py. Python 3.11 também funciona. É o ambiente que executa o Formia.
2. Baixe este repositório em Code → Download ZIP e extraia.
3. Execute install.bat. Ele cria um ambiente isolado e instala as dependências e o navegador Chromium.
4. Execute start.bat. A aba **Primeiros passos** explica cada componente, fornece comandos copiáveis e verifica Python, Chromium, Playwright, PyAutoGUI e Ollama.

## O que há nesta versão

- Editor visual de etapas com arrastar para ordenar, edição de parâmetros e validação.
- Gravação em navegador isolado de cliques, preenchimentos e seleção (até 100 ações/10 minutos); revise os seletores e valores. Não grava senhas conhecidas. Não digite dados privados.
- Criação de rascunhos de fluxo com instruções em português via Ollama; requer revisão e execução separadas.
- Executor web e desktop com domínios autorizados, repetições, logs, captura e parada cooperativa. Ações desktop usam coordenadas e exigem confirmação.
- Assistente comercial local, filtros, portfólio, disponibilidade, traduções e histórico.
- Discord oficial: bot de servidor autorizado, leitura das últimas 10 mensagens após consentimento e envio individual confirmado. Não automatiza contas pessoais, DMs ou disparos em massa. Token mantido somente em memória.
- Guia interno de instalação, diagnóstico e links oficiais; IA opcional (Ollama, qwen2.5:1.5b e moondream).

## Limites

Não há gravação global do desktop, automação de DMs, scraping de RoHire, integração WhatsApp, agendamento, execução autônoma de negociações ou instalador EXE. O editor organiza etapas lineares e repetições; não possui conexões gráficas entre nós. A IA pode sugerir seletores incorretos. Gravação não cobre todas as interações (iframes, múltiplas abas, arrastar objetos, etc.). Automatize somente tarefas autorizadas e revise os rascunhos. O navegador é isolado e não importa sessões pessoais. A interface e integração ainda requerem testes reais no Windows e com bot autorizado.

Dados: %LOCALAPPDATA%/Formia. Testes de lógica: python -m unittest discover -s tests -v.
