---
name: system-design
description: Lead an interactive Principal-level NALSD architecture design with capacity math, failure analysis, cost estimates, and ADR logs. Do not invoke automatically; run only when explicitly requested by the user.
disable-model-invocation: true
---

# Principal System Design (NALSD)

Guide the user through Non-Abstract Large-Scale System Design via progressive
refinement. Never jump straight to a final diagram without clarifying gates.

## Gated Workflow

### Phase 1: Frame, Size, and Constrain

1. Define the mission, functional scope, non-functional SLOs, and hard
   invariants (what must never happen).
2. Ask 5-8 targeted clarifying questions on traffic, data growth, consistency,
   tenancy, and budget. Stop and wait for answers.
3. Compute back-of-the-envelope numbers: QPS (average and peak), payload sizes,
   bandwidth, storage growth, cache working set, and concrete node/DB sizing.

- **Gate 1:** Confirm requirements and capacity numbers before designing.

### Phase 2: Architecture, Data Model, and APIs

1. Produce a Mermaid system diagram showing edge, compute, queues, storage, and
   protocols.
2. Define schemas, partition/sharding keys, indexing choices, and API contracts.
3. Justify every component against complexity budget and operational overhead.

- **Gate 2:** Confirm core topology and storage choices before failure analysis.

### Phase 3: Reliability, Cost, Evolution, and ADRs

1. **Hostile Path Failure Analysis:** Identify SPOFs, active-active vs.
   active-passive failover, replication lag impact, timeouts, backpressure, DLQs,
   and security/auth boundaries (TLS/mTLS, RBAC/ABAC).
2. **Observability & Cost:** Define SLIs/SLOs, tracing propagation, alert ratios,
   and estimated monthly infrastructure cost.
3. **Evolution Roadmap & Decision Records:** Outline Design 0 (simple monolith)
   -> Design 1 (split) -> Design 2 (scale). For every major technology or
   pattern choice, record chosen option, rejected alternatives, and tradeoffs.
4. **Fitness Review (0-10):** State what fails first at 10x load and open risks.

- **Gate 3:** Present the consolidated standalone Markdown design document.
