# Formia V0.11 · Community

Desktop website assistant for low-spec computers. The Windows application starts with Formia Lite (a deterministic offline assistant, not a generative language model). Local HTML generation, editing, embedded images, video frames, audit and export have no API fees.

## Quick start

Download the Windows artifact from a successful GitHub Actions run. Start Formia. Lite works without additional software. For actual generative conversation, extract the complete Windows ZIP, including the engine directory, and select **Ativar IA local**. The portable llama.cpp CPU runtime is included, without WinGet or Ollama. The first activation downloads the selected official Qwen 0.5B or 1.5B GGUF once and verifies its SHA-256; internet and available storage are necessary. Later inference is local and needs no API key. Optional providers: OpenAI, Claude, DeepSeek, OpenRouter free models and locally installed Ollama models. External providers require user credentials; there is no shared free API quota or Formia credit system. OpenRouter availability and limits depend on its service. Check your real daily quota and available free models in Settings; a 429 can indicate a busy provider rather than exhausted daily quota. The app falls back to clearly labeled offline rules on free-provider throttling, never a paid cloud model. Groq is a separate optional API provider with its own credentials and plan limits.

## Core workflow

- Chat or explicit creation: general conversation uses plain text; site creation uses compact structured design plans. Seven reusable design profiles compile HTML locally, with distinct illustrations and a gallery of full site previews.
- Targeted edits: small changes send the document outline rather than embedded media or the whole site; validated CSS/text patches preserve the rest. Complex edits still require the visual/code editor or a redesign.
- Templates create editable projects immediately. Projects use IndexedDB for embedded assets. Import local HTML, attach a supported photo and ask to insert it, or attach an MP4/WebM video and explicitly ask to add frame animation.
- Motion Engine extracts up to 36 frames with crop/trim/FPS controls from browser-decodable videos. It compacts the sequence into a sprite and inserts a scroll-driven animation (loop fallback), with reduced-motion support. No external FFmpeg/Python/GPU setup for this path.
- Vision measures actual static layout at 320, 375, 768, 1024 and 1440px. It checks horizontal overflow, small text, broken anchor links and missing alt attributes. It is not a full aesthetic critic or performance benchmark.
- Canvas (GrapesJS): retains internal CSS, embedded raster images and safe links, but removes scripts and does not load remote assets while editing. External stylesheet imports and complex dynamic projects are not supported by the static editor. Review changes before saving. Original property editor and code editor are available.
- Export standalone HTML or ZIP with index.html and embedded assets. Publication through optional Netlify credentials (or manual hosting) requires external hosting/account and is not free by guarantee. Review exported source before deployment.

## Optional advanced studio

Install only when needed. Use Python 3.11 in a virtual environment and run:
```
python -m pip install -r local-tools/requirements.txt
python -m pip install -r local-tools/requirements-ai.txt
python -m pip install -r local-tools/requirements-browser.txt
python -m playwright install chromium
python local-tools/server.py
```
The service binds to loopback. External FFmpeg, Lighthouse, TripoSR and RIFE require installation/checkouts and model weights; CUDA is required for the current local LTX path. Kokoro may require eSpeak NG. These optional integrations are experimental, not bundled or verified by the core browser smoke tests. See docs/INTEGRATIONS.md. Never install untrusted model or script repositories. Model and upstream licenses apply independently.

## Development / validation

Node 22+, Rust stable, Windows C++ tools and WebView2.
```
npm install
npm run tauri -- icon public/logo.svg
npm run tauri dev
npx playwright install chromium
npm test
```
GitHub Actions typechecks and builds the frontend, executes offline Chromium smoke tests (conversation, site generation, patches, persistence, templates, layout audit, video frame extraction, viewport), checks Python syntax, builds the native executable and checks process startup. A successful build does not certify every external provider, model or physical PC. Do not claim full runtime compatibility without real hardware tests.

## V0.11 additions

- Local setup shows CPU/RAM and recommended model, installation stages, byte-based model download progress, approximate remaining time and cancellation. Download speed is network-dependent; the engine is bundled in the Windows ZIP. Supported portable local models: Qwen 2.5 0.5B and 1.5B.
- Chats can be renamed, pinned, archived, restored, deleted, locked against editing (not encrypted), and exported as HTML. A public snapshot requires explicit consent and a separate Netlify site with configured credentials. No automatic hosting service is bundled.
- Design catalog incorporates 141 UX guidelines, 34 landing patterns and 74 font pairings adapted from UI/UX Pro Max under MIT; Pagehaus portfolio template is adapted under MIT. See licenses/ for notices. Original demos use replaceable CSS illustrations, not licensed photographic stock. Templates include sample copy, not verified claims about a real business.
- Browser regression tests include chat controls, offline briefing, simulated provider throttling and hardware progress, and share export. Mocked integration tests do not certify actual third-party availability or a successful download on every PC.

## V0.11 — portable Windows package
Extract the entire ZIP, including the engine folder, and start formia.exe. The pinned llama.cpp CPU engine is distributed with the application (MIT license); no separate WinGet or Ollama install is needed for Formia AI. Click Ativar IA local and choose the official Qwen 2.5 0.5B or 1.5B Q4_K_M GGUF. Downloads are resumable and SHA-256 checked. Internet is required for the initial model download; inference is local. Ollama remains an optional legacy provider. New MIT-licensed static template adaptations from Novpix and Freeframe include inline styles and artwork. They contain demo copy in English, example business details and no real reservation backend; review and personalize before publishing. See licenses/.

### Client-site workflow

The local composition pass adds distinct profile styles, explicit scroll-driven CSS motion with static/reduced-motion fallbacks, and structured editable example sections instead of empty placeholders. Animation guidance follows the free Motion AI Kit documentation (https://motion.dev/docs/ai-kit); the CSS implementation is original. Persistent project revisions retain up to six previous versions under a 16 MiB limit. These features do not require a cloud provider. The software remains a static site builder, not a full-stack application runtime. Review all demo content and visual quality before delivery. No subscription billing or hosted cloud inference is included.
