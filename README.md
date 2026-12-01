# Formia

Crie sites extraordinários.

Open-source desktop website builder focused on professional design and automated cinematic web animations.

## Status — V0 experimental

Initial React/TypeScript interface and Tauri 2/Rust shell. Light/dark themes, window controls, navigation and local project metadata are implemented in source. File selection currently stores names only. Templates, AI, actual project import, website preview and motion generation are not implemented. No build or Windows runtime verification has been completed yet. Installer bundling is disabled until native icons and packaging are ready.

## Run locally

Install Node.js 22+, Rust stable, Microsoft C++ Build Tools and WebView2 on Windows.

```sh
npm install
npm run tauri dev
```

For browser-only UI development: `npm run dev`. Native window buttons require Tauri.

## License

See LICENSE. Third-party models and assets require separate license review.
