# Formia V0.3 — Integrações

Implementadas: Tauri, React, Lucide, Geist, API OpenAI Chat Completions e Ollama via backend Rust/reqwest. Chaves apenas em memória durante a sessão. Nenhuma chave no repositório.

Motion (MIT): biblioteca usada nas transições do aplicativo. https://github.com/motiondivision/motion

Candidatos, ainda não integrados: UI/UX Pro Max (https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), Three.js, MobileSAM, Rembg, Depth Anything V2 Small, LTX Video, FFmpeg e Playwright. Revisar licença de cada versão e pesos antes de incorporar. Cloudflare não é uma biblioteca única; não foi identificado o repositório específico mencionado. Não instalar projetos indiscriminadamente.

Segurança: iframe sandbox sem scripts, política de conteúdo restritiva na prévia, endpoints fixos para IA. Não executar código gerado no processo principal. HTML exportado deve ser revisado antes de publicar.

Não há geração de vídeo ou imagem por IA nesta versão. A prévia não executa JavaScript de sites.
