# Demo Agent Client

Vue 3 + TypeScript + Vite frontend for Demo Agent.

## Commands

```bash
npm install
npm run dev
npm run build
npm run preview
```

The production build is emitted to `client/dist`. The FastAPI app serves that
directory first so the pywebview desktop shell can load the same routed Vue app.

## Routing

The app uses Vue Router hash history. Routes such as `/#/chat`, `/#/sessions`,
`/#/tools`, and `/#/trace` work from the browser and the desktop webview without
server-side route rewrites.
