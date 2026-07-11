# Athlord Dashboard (frontend)

Next.js (App Router) + React + TypeScript + Tailwind. 3D biomechanics via Three.js/WebGL and
data-dense graphs via D3.

## Structure

```
frontend/
├── app/            # routes (App Router): coach / athlete / medical dashboards
├── components/     # UI + visualization components (skeleton overlay, force graphs, timelines)
├── lib/            # API client + generated types (from backend OpenAPI) + hooks
└── ...config
```

## Develop

```bash
npm install
npm run dev        # http://localhost:3000
npm run typecheck
```

## Planned views (Phase 9)

Interactive video, timeline, skeleton overlay, joint angles, heatmaps, movement/force/fatigue/
performance graphs, decision & reasoning timelines, scientific reports with citations, and the
coach / athlete / medical dashboards.

Contracts (`lib/generated/`) are generated from the backend OpenAPI schema, which is derived
from `libs/athlord-contracts`, keeping the UI and API in lockstep.
