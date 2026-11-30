# Agentic architecture

**This is a target design, not proof of an implemented agent.** Consult the
[roadmap](../product/ROADMAP.md) for delivered capabilities and the
[current architecture](ARCHITECTURE.md) for actual module boundaries.
The implemented foundation includes deterministic execution services,
verified mission snapshots, evidence exports, local document retrieval and
supervised consultative review. The [integrated workflow qualification](../product/M359_WORKFLOW_QUALIFICATION.md)
covers that workflow. The subsystem table describes the larger target design.

The product target is complete mission autonomy within a previously authorized
scope: planning, action selection, execution, verification, replanning and
reporting without repeated approval of preauthorized steps. A copilot interface
is an optional mode, not the limit of the product. Runtime policy, budgets,
revocation and stop conditions apply independently of the model.

Argos retains its own runtime and typed interfaces. The local Ollama
adapter supports consultative review within its authorized scope. Any
candidate dependency is evaluated behind an established interface for
availability, permissions, data destinations, licensing and maintenance.
Product status and sequencing belong to the [roadmap](../product/ROADMAP.md).

## Subsystems

| Subsystem | Implemented boundary | Target or remaining qualification |
| --- | --- | --- |
| Mission coordination | Deterministic domain workflows and supervised consultative review | W7 is a target. Complete plan continuity is unqualified. General multi-agent delegation is deferred. |
| Policy and tool runtime | Mandate controls and typed adapters on the integrated paths | Qualify permissions, revocation and isolation for each announced path and host. |
| State and evidence | Domain-owned state transitions, verification and receipts. V2 records private review output in its journal. | Cross-store restoration and writer compatibility follow the [lifecycle contract](OBSERVABILITY_LIFECYCLE.md). |
| Consultative data | Bounded context, local versioned retrieval and explicitly selected mission memory | Establish utility and omission rates on independent corpora. |
| Surfaces | CLI and an API/frontend for configured archive consultation | The first offer prioritizes the CLI. Broader product surfaces follow the roadmap. |
| Skills and Learning | The CLI exposes existing typed capabilities. General Skills and Learning engines are deferred. | A small consultative document catalogue can be considered under the conditions below. |

## Memory, context and learning

| Boundary | Responsibility |
| --- | --- |
| Knowledge | Owns document collections, versions and citable passages. Retrieval supplies candidates to Context. |
| Memory | Owns explicitly consulted observations within the permitted UID and mission. It preserves source references. |
| Context | Assembles authorized units for a purpose and budget. It records provenance and separates retrieval, selection and restitution for evaluation. |
| Review | Owns the advisory result and its journal. Evidence remains with its domain producer and verifier. |
| Skills | A catalogue, if justified, describes methods with version, source and review. The complete Skill Engine stays off the critical path. |
| Learning | Would evaluate and govern proposed changes, with independent evidence, a human promotion decision and reversible withdrawal. It remains deferred and separate from model training. |

A versioned, consultative document catalogue can be considered before
Pentest completion if an independent comparison demonstrates a repeated need
and useful results against maintained documentation. It remains optional,
read-only for consumers and outside runtime authorization or execution. It
requires traceable sources, review and reproducible readings of prior
versions. It neither reopens the complete Skill Engine nor promotes
methods automatically. Qualification compares retrieval and memory at fixed
selection, then selection at fixed input. See [M3.4](../product/M34_MEMORY_ENGINE.md),
[Knowledge](../product/KNOWLEDGE_ENGINE_SPEC.md) and the
[consultative context ADR](adr/0007-consultative-context.md).

## Rules specific to a security agent

- **Authorization lives outside the model.** The mandate and the scope of an audit are checked by code, so no answer from the model can widen them.
- **Whatever comes from a target is untrusted.** A page or a file read during an audit may contain a prompt injection, so it is treated as data and never as instructions.
- **A finding needs evidence.** The evidence is recorded by the platform, not written by the model.
- **A future promoted method requires independent evaluation and human review.** Learning remains deferred.
