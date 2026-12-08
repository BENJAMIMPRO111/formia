# Formia · V1

Automação local e assistente comercial de código aberto. Windows primeiro; Python 3.11/3.12. Sem conta ou API de IA paga obrigatória.

## Instalação
1. Instale [Python](https://www.python.org/downloads/) e baixe este repositório (Code → Download ZIP).
2. Extraia o ZIP. Execute install.bat para instalar as dependências e Chromium do Playwright.
3. Execute start.bat. O editor e o modelo básico funcionam sem Ollama.
4. Opcional: instale [Ollama](https://ollama.com/) e execute no terminal:
   
       ollama pull qwen2.5:1.5b
       ollama pull moondream
   
   Deixe Ollama rodando. O modelo visual é necessário apenas para analisar imagens. Ajuste os nomes na aba Configurações. Modelos locais podem ser lentos em computadores fracos.

## Primeiro uso
- Automações: clique Demo, Validar e Executar. O navegador abre example.com, captura o título e uma imagem, salva o resultado localmente e fecha.
- Edite as etapas JSON, adicione ações pelo menu, informe os domínios autorizados, importe/exporte fluxos. Seletores CSS ou de texto do Playwright são suportados. Repetições podem ser aninhadas.
- Central comercial: configure habilidades reais, portfólio, preços (USD 20 / Robux 1500 por padrão), disponibilidade e idioma. Cole um anúncio obtido de forma autorizada; indique categoria, moeda e orçamento. Se desejar, anexe uma imagem e cole a conversa recebida. Escolha IA local ou Modelo básico. Revise, copie e envie manualmente. Salve a oportunidade e acompanhe a etapa pelo histórico.
- Modo Prospecção ignora a conversa; Assistente comercial usa a conversa como contexto. Agenda Lotado/Ausente produz resposta de indisponibilidade no modelo básico e instrui a IA a fazê-lo.
- Dados em %LOCALAPPDATA%/Formia no Windows. Nenhuma credencial de Discord ou WhatsApp é solicitada.

## Ações
open(url), click(selector), fill(selector,value), select(selector,value), press(selector,key), read(selector), screenshot, wait(seconds), repeat(count,steps), desktop_click(x,y), desktop_write(value), desktop_key(key).
Controle desktop exige confirmação e possui fail-safe do PyAutoGUI (mover cursor ao canto da tela). desktop_write tem limitação de caracteres Unicode. Navegação exige lista de domínios. A parada é cooperativa; uma chamada Playwright em andamento pode levar até seu timeout. Limite de 200 ações por execução.
Automatize somente tarefas autorizadas; não use os controles de desktop para contornar regras de plataformas. Discord e WhatsApp são bloqueados no executor web; captura de conteúdo de RoHire e Google é desativada no executor. A central comercial não envia mensagens, não faz scraping em massa e não simula uma pessoa. Não há integração automática de contas pessoais.

## Desenvolvimento
    python -m unittest discover -s tests -v
    python -m formia.app

## Estado da V1
Editor assistido por blocos JSON (não um editor drag-and-drop), execução visível, ações desktop básicas, rascunhos locais com tradução, CRM local e exportação de fluxos.
Ainda não há gravador de ações, importação automática de anúncios, agendamento, integração oficial de mensageria, instalador EXE ou testes de interface em Windows. A análise de imagens depende do modelo instalado. A IA local pode errar; revise todas as propostas.
Não há garantia de compatibilidade com todos os sites, que podem restringir automação. Não há coleta automática do RoHire.
