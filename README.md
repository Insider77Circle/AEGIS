# AEGIS

**ARTEX, inverted.** AEGIS takes the ARTEX autonomous penetration-testing
architecture — its multi-agent planner–worker loop, persistent SQLite asset
graph, and recording proxy — and turns it from a continuous offensive engine
into a **defensive asset guard**: a system that watches infrastructure,
verifies exposure without disruption, and proposes least-privilege
remediation for human approval.

> A note on framing: offensive frameworks and their operators are studied —
> passively, from public signals and in controlled environments — so we can
> build better defensive products to detect and block this class of tooling.
> AEGIS is that defensive product line. It contains no exploit payloads.

## Status

**SCAFFOLD (2026-12-15).** This repository currently holds the founding
architecture and the inverted-subsystem skeletons under `guard/`. The ARTEX
base import and the deep subsystem rewiring are Phase 1 work, gated per
batch. Nothing here is wired to any live environment.

## Doctrine

- **Verification is autonomous; mutation is not.** Read-only state checks
  run without approval. Every state-changing remediation is a *proposal
  object* (a diff) that enters a human approval queue. Nothing writes to a
  protected environment on the planner's own authority.
- **Blast-radius budgeting.** Before dispatch, every planned action is
  classified READ_ONLY / REVERSIBLE / DISRUPTIVE. DISRUPTIVE actions
  (restarting core services, blocking primary gateways, broad firewall
  changes) cannot be scheduled without explicit escalation, even as
  proposals beyond a named scope.
- **Baselines before alerts.** The asset graph stores known-good state
  (expected ports, authorized processes, approved certificates). Drift
  from baseline — not raw scanner output — is what opens a remediation
  cycle.
- **Signatures from evidence.** The recording proxy's captured probing
  traffic is used to *synthesize candidate* WAF / rate-limit / detection
  rules. Candidates are proposals; pushing a rule to an edge defense is a
  state change and passes the same approval gate.

## The four inversions

| ARTEX subsystem | Offensive form | AEGIS form |
|---|---|---|
| Planner loop | Runs until attack surface exhausted | Trigger-driven: SIEM/EDR webhooks, deployment events, CVE feeds open "engagements" |
| Workers | Exploit execution, bypass-permissions | Read-only verification first; remediation executors behind HITL gates |
| Asset graph (SQLite) | Discovered hosts / endpoints / vulns | Same graph + known-good baselines + continuous drift diffing |
| Recording proxy | Logs outbound exploit traffic | Sits in front of internal APIs / honeypots; captured probing becomes candidate signatures |

Detail: [ARCHITECTURE.md](ARCHITECTURE.md).

## Relationship to the rest of the line

- **ARTEX** (BaaRai/ARTEX, AGPL-3.0) — the base architecture.
- **REVENANT** — the governed learning layer that studies ARTEX-class
  frameworks. AEGIS is the defensive application that study feeds.
- **Module 1 / Ghost Reaper** — detection-side registry and fingerprinting;
  complementary, not merged.

## License

AEGIS is a derivative of ARTEX (AGPL-3.0) and is therefore AGPL-3.0 itself.
The full ARTEX license text arrives with the Phase 1 base import.
