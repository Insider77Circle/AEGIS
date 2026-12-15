# AEGIS — Architecture: the four inversions, mapped to ARTEX

Base: BaaRai/ARTEX (community continuation of Autumn-27/ARTEX), AGPL-3.0.
ARTEX subsystems referenced by role: planner loop, worker executors,
SQLite state store, recording proxy.

## 1. Planner loop → trigger-driven defensive planner

ARTEX's planner runs open-ended until the target's attack surface is
exhausted. AEGIS replaces the open-ended drive with **event intake**:

- **Event sources** (adapters in `guard/planner/triggers.py`): SIEM/EDR
  webhook alerts, infrastructure deployment events (new host / new service /
  new subdomain), incoming CVE feed items matched against the asset graph.
  Each event opens an *engagement* with a defensive objective.
- **Defensive system prompts**: objectives are verify-exposure,
  validate-patch-state, generate-least-privilege-remediation. The
  pre-authorized exploitation prompt set does not carry over.
- **Blast-radius budgeting** (`guard/planner/budget.py`): every candidate
  task is classified before dispatch —
  `READ_ONLY` (state checks; free to schedule),
  `REVERSIBLE` (config change with a known inverse; proposal-only, HITL),
  `DISRUPTIVE` (service restarts, gateway blocks, broad network policy;
  escalation required before it may even be proposed at scope).
  The planner cannot dispatch outside the budget for the engagement's
  autonomy tier.

## 2. Workers → verify first, remediate by proposal

- **Verification workers** (`guard/workers/verify/`): non-intrusive checks
  only — TLS configuration, exposed-port confirmation against baseline,
  authentication-boundary tests that do not authenticate, CVE *condition*
  checks (version/config presence) rather than exploitation. Destructive
  payloads are stripped from the execution environment by construction:
  the verify toolkit has no write primitives.
- **Remediation executors** (`guard/workers/remediate/`): Ansible /
  Terraform / firewall-WAF API / SSH-hardening tooling — but a remediation
  worker never executes against a target. It produces a **proposal**: the
  exact diff (playbook, plan output, rule, policy change) plus expected
  effect and rollback. Execution happens only after approval, by the
  approved executor path, with the approval receipt recorded.
- **HITL gate** (`guard/approvals/`): ARTEX's bypass-permission default is
  inverted. Any task whose action class is not READ_ONLY routes to the
  approval queue. The queue is the only path from proposal to execution.

## 3. Asset graph → baselines + drift

ARTEX's SQLite store tracks discovered hosts, endpoints, vulnerabilities.
AEGIS extends the schema (`guard/state/baseline.schema.sql`):

- `baselines` — known-good state per asset: expected open ports,
  authorized running processes, approved certificate fingerprints,
  approved configuration digests.
- `observations` — timestamped live-state reads from verification workers.
- `drift_events` — computed diffs (observation vs baseline). A drift event
  is the trigger that opens a planner remediation cycle; an observation
  that matches baseline closes silently.

Baselines are **set by a human** (or imported from a reviewed inventory).
The system never silently promotes observed state to baseline — that would
launder drift into approval. Baseline changes are themselves proposals
through the approval queue.

## 4. Recording proxy → telemetry & signature synthesis

ARTEX's proxy records outbound traffic for evidence. AEGIS places the
proxy in front of critical internal APIs and honeypot segments and records
*inbound* probing:

- Captured request/response pairs from unauthorized probing are clustered
  (`guard/proxy/signatures.py`) into **candidate** behavioral signatures:
  WAF rules, rate-limit policies, detection patterns.
- A candidate signature is a proposal object like any remediation: it
  enters the approval queue with its evidence (the captured pairs that
  produced it) attached. Nothing is pushed to an edge defense unapproved.

## Autonomy tiers

| Tier | Verify | Propose | Execute remediation | Push signatures |
|---|---|---|---|---|
| 0 — Observe (default) | autonomous | autonomous | never | never |
| 1 — Assisted | autonomous | autonomous | human-approved, per item | human-approved, per item |
| 2 — Bounded (lab only) | autonomous | autonomous | auto within a named lab scope + budget | auto within lab scope |

Tier 2 exists for isolated ranges only. There is no tier in which AEGIS
executes state changes against production infrastructure autonomously.

## Phase plan

- **Phase 0 (this commit):** architecture, doctrine, subsystem skeletons.
- **Phase 1:** import ARTEX base; rewire planner intake; strip worker
  toolkits to the verify set. Per-batch, on the owner's word.
- **Phase 2:** baseline schema live in the SQLite store; drift diffing on
  a lab range.
- **Phase 3:** remediation proposal pipeline + approval queue execution
  path, lab scope only.
- **Phase 4:** proxy signature synthesis against honeypot captures.
