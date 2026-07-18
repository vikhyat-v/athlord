# Architecture Decision Records (ADRs)

ADRs capture significant, hard-to-reverse decisions and their context. We follow the
Nygard format. Status is one of: Proposed, Accepted, Superseded.

| ADR | Title | Status |
| --- | ----- | ------ |
| [0001](0001-microservices-ddd.md) | Microservices with Domain-Driven Design | Accepted |
| [0002](0002-event-driven-pipeline.md) | Event-driven, choreographed analysis pipeline | Accepted |
| [0003](0003-polyglot-persistence.md) | Polyglot persistence | Accepted |
| [0004](0004-scientific-agent-contract.md) | Uniform `ScientificAgent` port & `Finding` contract | Accepted |
| [0005](0005-master-agent-langgraph.md) | LangGraph-based Master Reasoning Agent | Accepted |
| [0006](0006-transactional-outbox.md) | Transactional outbox & idempotent inbox | Accepted |

New ADRs: copy `template.md`, increment the number, and add a row above.
