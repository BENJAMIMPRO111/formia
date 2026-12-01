# Formia V0.7 Community

Free local-first desktop website assistant. No Formia credits. Optional paid cloud services use user-owned credentials.

## Basic setup
Install Ollama and run `ollama pull qwen2.5-coder:3b`. Start Ollama and select it in Settings. Basic chat, skills, HTML generation and editing require no paid API.

## Optional local studio
Use Python 3.11 in a virtual environment from the repository root:
```
python -m pip install -r local-tools/requirements.txt
python -m pip install -r local-tools/requirements-ai.txt
python -m pip install -r local-tools/requirements-browser.txt
python -m playwright install chromium
python local-tools/server.py
```
Only install packs needed. AI dependencies and weights are large; use a CUDA-compatible PyTorch installation for GPU inference. Models download on first use. Kokoro may require eSpeak NG and phonemizer dependencies. Install FFmpeg on PATH separately. Install Lighthouse CLI (`npm install -g lighthouse`) and Chrome; on Windows ensure the lighthouse launcher is available to Python. Configure existing trusted TripoSR and RIFE checkouts and their own dependencies/weights using FORMIA_TRIPOSR_DIR and FORMIA_RIFE_DIR; optionally set FORMIA_TRIPOSR_PYTHON and FORMIA_RIFE_PYTHON to their environment's Python executable. Do not run untrusted checkouts. Consult upstream installation instructions and model licenses.

In Recursos > Motores locais, select an engine. Three.js GLB/OBJ viewer is in Recursos > 3D. GrapesJS is in Workspace; its sanitized import intentionally drops original CSS and assets, and saving requires confirmation. The original property editor remains available. Browser tests run isolated static HTML, not arbitrary interactive scripts. Model quality and performance depend on hardware. No bundled Python environments or model weights yet; all new integrations are experimental and require end-to-end validation.

Upstream projects: https://github.com/hexgrad/kokoro ; https://github.com/huggingface/diffusers ; https://github.com/Lightricks/LTX-Video ; https://github.com/VAST-AI-Research/TripoSR ; https://github.com/mrdoob/three.js ; https://github.com/GrapesJS/grapesjs ; https://github.com/microsoft/playwright ; https://github.com/GoogleChrome/lighthouse ; https://github.com/FFmpeg/FFmpeg ; https://github.com/hzwer/ECCV2022-RIFE . Review licenses and model terms before redistribution or commercial use.

## Development
Node 22+, Rust stable, Windows C++ tools and WebView2. Run npm install, npm run tauri -- icon public/logo.svg, npm run tauri dev. GitHub Actions builds the Windows executable.
