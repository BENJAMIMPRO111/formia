# Formia

Crie sites extraordinários.

Open-source desktop website builder focused on professional design and automated web animations.

## V0.4 experimental

Chat-driven creation and revision using OpenAI or Ollama, local HTML templates, sandboxed preview, visual layer/property editor, HTML export, Openverse reference search (opt-in), audio recording/upload with OpenAI Whisper API, system speech synthesis, external browser links with confirmation, and manual publishing via Netlify Drop.

Configure the provider in Settings. OpenAI requires an API key and separate billing. The key is held only in session memory. Ollama requires a running local server. Text and audio are sent to the selected service as applicable. Audio transcription currently requires OpenAI. Openverse queries are external and thumbnails may be unavailable. References are not automatically licensed for every commercial use; check attribution and terms. Preview blocks scripts and external resources. General file attachments retain names only. Review exported HTML before publishing.

Not implemented: offline speech recognition, natural neural TTS, Chrome automation, automatic deployment, full Figma-style canvas, AI image/video generation, advanced 3D or cinematic motion, visual QA. Native runtime and compilation of this revision remain to be verified.

## Development

Install Node.js 22+, Rust stable, Microsoft C++ Build Tools and WebView2 on Windows.

```sh
npm install
npm run tauri -- icon public/logo.svg
npm run tauri dev
```

GitHub Actions compiles experimental Windows executables. See LICENSE and docs/INTEGRATIONS.md (initial integration plan).
