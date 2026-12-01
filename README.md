# Formia V0.6 Community

Local-first open-source website creation assistant. No Formia credits, subscriptions, or payment system. Optional external APIs bill users directly.

## Local setup

Install Ollama and run `ollama pull qwen2.5-coder:3b`. Start Ollama, select it in Formia settings. Existing provider preferences are preserved. Local chat, design skills, automatic structural HTML review, manual editor and CSS motion require no paid API. Hardware, electricity and model downloads remain user responsibilities.

### Optional CPU media tools

Install Python 3.11, create a virtual environment, then from the repository root:

```sh
python -m pip install -r local-tools/requirements.txt
python local-tools/server.py
```

The server binds only to 127.0.0.1:7869. Faster Whisper tiny INT8 and rembg u2netp download weights on first use. With Ollama selected, audio transcription uses this local service. Background removal is available in Recursos > Movimento local. These services are not bundled in the executable yet. Review model licenses before redistribution.

## Optional cloud

OpenAI text/image/speech, Replicate video and Netlify deployment require separate credentials and may incur charges. No automatic paid fallback. Keys are held in session memory. Preview isolates HTML and blocks scripts. Chrome integration is an isolated load test, not an autonomous browser agent. Full Figma parity, local neural TTS, image/video diffusion, 3D reconstruction and advanced visual testing remain incomplete.

## Development

Node 22+, Rust stable, Windows C++ tools and WebView2. Run `npm install`, `npm run tauri -- icon public/logo.svg`, `npm run tauri dev`. GitHub Actions builds Windows artifacts. New integrations are not runtime validated.
