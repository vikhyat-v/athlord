# Diagrams

Mermaid (`.mmd`) source for Athlord's architecture diagrams. Render in any Mermaid-aware viewer
(GitHub, VS Code Mermaid preview, or the Mermaid CLI `mmdc`).

| File | Diagram |
| ---- | ------- |
| `c4-context.mmd` | C4 L1 — system context (actors & external systems). |
| `c4-container.mmd` | C4 L2 — service/container map. |
| `pipeline-sequence.mmd` | Sequence — end-to-end analysis pipeline (happy path). |
| `deployment.mmd` | Kubernetes deployment topology. |
| `er-core.mmd` | ER — core operational data model (Phase 1 preview). |
| `er-operational.mmd` | ER — implemented operational schemas: identity, registry, medical, orchestrator (Phase 3). |
| `er-corpus.mmd` | ER — RAG corpus catalog + Qdrant link (Phase 3). |

To export SVGs:

```bash
npx @mermaid-js/mermaid-cli -i c4-container.mmd -o c4-container.svg
```
