# Upstream choices

- llama.cpp (MIT): pinned portable CPU inference runtime included, with SHA-256 verification. Architecture follows the local-engine approach used by Jan; no Jan source copied.
- UI/UX Pro Max (MIT): selected UX, typography, layout knowledge imported; notices in licenses.
- Novpix and Freeframe (MIT): three real adapted layouts, local artwork, original notices retained. Demo data is labeled; review and replace before publication.
- Bolt.diy (MIT): reviewed agent-loop and provider structure; Formia uses its own bounded structured composition, revision and preview pipeline rather than a full WebContainer runtime. No Bolt code copied.
- Dyad: architecture reference for local projects and edits; mixed license reviewed, no code copied.
- Shadcn UI (MIT): interface design reference, no new framework or dependency required.
- Motion AI Kit: official free animation guidance consulted, original CSS motion pass; no premium Motion+ examples or paid tools copied.
- Puter: official documentation confirms user-pays cloud model with a finite monthly free allowance; it is not an unlimited free backend. Desktop popup/origin support and billing guardrails are unverified. Not enabled or bundled to avoid an unreliable or potentially billable default.
- No paid model is selected automatically. APIs remain explicit options.

## Validation limits

GitHub CI runs browser regression tests, Windows build and a real Qwen 0.5B CPU smoke inference. This is not a benchmark on the user's i3-6006U or a guarantee of production-grade visual quality. Templates have illustrative content, not complete client assets. Local models have limited reasoning and code generation quality.
