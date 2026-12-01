# V0.9 implementation and verification boundaries

## Core (no extra dependencies at user setup)
React, Tauri, IndexedDB, Motion, DOMPurify, fflate. Formia Lite is an offline rules engine. Design DNA compiles seven layout profiles from structured plans. Project Media uses the browser video decoder/canvas for image and sprite extraction. Vision performs layout measurements in a script-disabled iframe. GrapesJS and Three.js are lazy-loaded. Export HTML/ZIP includes embedded resources.

## Optional local AI
WinGet-guided Ollama installation, Qwen 2.5 1.5B, API chat with short context/JSON mode and capped output. Model quality depends on hardware and model. No shared paid or free cloud credentials. OpenRouter free models require user credentials and limits are enforced by the provider; other provider APIs may bill users.

## Advanced experimental engines
Kokoro, Faster Whisper, rembg, Diffusers SD-Turbo and LTX, TripoSR, RIFE, FFmpeg, Playwright, Lighthouse. The optional Python server needs its own dependencies; do not describe them as installed or tested just because an adapter exists. Source locations: https://github.com/hexgrad/kokoro, https://github.com/SYSTRAN/faster-whisper, https://github.com/danielgatis/rembg, https://github.com/huggingface/diffusers, https://github.com/Lightricks/LTX-Video, https://github.com/VAST-AI-Research/TripoSR, https://github.com/hzwer/ECCV2022-RIFE, https://github.com/FFmpeg/FFmpeg, https://github.com/microsoft/playwright, https://github.com/GoogleChrome/lighthouse. Review code and model licenses before distribution.

## Test policy
A green CI is required for Windows artifact distribution; test coverage does not establish full external-service compatibility. Record actual test outcomes and avoid claiming untested capabilities. Paid calls or publication require user configuration and explicit action. Generated HTML is treated as untrusted in preview. 
