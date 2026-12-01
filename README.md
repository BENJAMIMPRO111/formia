# Formia

Crie sites extraordinários.

Open-source desktop website builder for professional design and automated web animations.

## V0.3 experimental

Conversation-first workspace, explicit website generation, OpenAI and Ollama text integration, local project metadata, HTML editing/export, sandboxed preview, responsive template library and Motion-powered UI transitions.

Configure your provider and model in Configurações. OpenAI requires your own API key and billing; keys are kept only in session memory. Ollama requires a locally running server and a downloaded model. Conversation text is sent to the selected provider. Attachments currently retain filenames only and are not sent to models. Image/video generation, visual inspection, full project import and cinematic motion are not implemented. Preview blocks scripts and external resources. Review exported code before publishing.

## Development

Install Node.js 22+, Rust stable, Microsoft C++ Build Tools and WebView2 on Windows.

```sh
npm install
npm run tauri -- icon public/logo.svg
npm run tauri dev
```

Browser preview: npm run dev (native AI and window controls require Tauri). GitHub Actions compiles experimental Windows executables. This revision has not yet been runtime-tested.

See [integration notes](docs/INTEGRATIONS.md) and LICENSE.
