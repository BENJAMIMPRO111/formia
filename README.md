# Formia · V1.4

Estúdio local de automação e assistente comercial, open source (MIT), Windows 64 bits.

## Instalação (Windows)

1. Abra [Releases](https://github.com/BENJAMIMPRO111/formia/releases).
2. Baixe **FormiaSetup.exe** de uma versão publicada. Execute o instalador e abra Formia pelo menu Iniciar. Python, Chromium e bibliotecas estão incluídos; não é necessário instalar Python separadamente.
3. Na tela Primeiros passos, clique **Instalar IA local** se desejar Ollama e o modelo de texto. Marque análise de imagens apenas se precisar. O Formia verifica a assinatura do instalador Ollama antes de executá-lo. A instalação requer internet e espaço em disco. O aplicativo funciona sem IA.
4. Clique Começar. O editor visual permite gravar ações, ordenar etapas, gerar rascunhos por IA e executar após revisão.

O instalador é gerado e publicado pelo workflow Windows somente depois dos testes. Se ainda não existir uma release V1.4, consulte [Actions](https://github.com/BENJAMIMPRO111/formia/actions). O instalador Formia não é assinado digitalmente nesta versão; o Windows pode avisar sobre publicador desconhecido. Não desative proteções de segurança.

## Desenvolvedores

Python 3.12 ou 3.11, install.bat, start.bat. Testes: python -m unittest discover -s tests -v. Para testes Chromium: configure FORMIA_BROWSER_TEST=1. A compilação Windows usa PyInstaller e Inno Setup.

## Visual 1.3

Identidade visual própria, menu lateral e tela inicial em CustomTkinter, onboarding em cartões, editor com linhas legíveis e instalador com banner e ícone. As telas técnicas preservam os componentes ttk e a lógica existente.

## Funcionalidades e limites

Editor visual linear, gravação web em sessão isolada, automação web/desktop, repetições, diagnósticos, IA local opcional, propostas e histórico comercial, bot oficial Discord em canais autorizados (envio individual confirmado). Não automatiza contas pessoais, DMs, disparos em massa ou scraping de RoHire; não tem integração WhatsApp, gravador desktop global, editor de nós conectados ou automação comercial sem revisão. A IA pode errar seletores e textos. Use apenas tarefas autorizadas.

Dados locais em %LOCALAPPDATA%/Formia. A compilação Windows testa lógica, navegador real, abertura da UI e instalação/execução do EXE. Ainda é necessário testar manualmente a instalação Ollama, diferentes resoluções, gravação em sites permitidos e integração com bot real.

## Atualização visual

A aba IA local permite escolher e instalar modelos individualmente. Os ícones são ilustrações próprias, não logotipos oficiais. Central comercial sincroniza até cinco canais de servidor autorizados a cada 20 segundos, enquanto conectada; credenciais e mensagens em memória, nomes/IDs locais. Envio individual confirmado, como bot. Não acessa DMs pessoais. Propostas e contatos locais permanecem disponíveis. A tela inicial recebe instruções e encaminha ao editor para revisão. Modelos e integrações reais requerem validação manual.
