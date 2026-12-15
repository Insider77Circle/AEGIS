# AEGIS — Phase 1 Build Pack

*Generated 2026-12-15 by the Research & Innovation Engine pass (Agent X
generation → Meta-Architect synthesis → JEV Architectural Novelty Gate),
commissioned by the repo owner with VARIATOR chained for defensive tool
combinations (see `variator-chains.md`). Design and documentation only:
no ARTEX code is imported by this pack, and no batch below is authorized
until the owner approves it individually.*

> Framing, per the repo's standing rule: offensive frameworks and their
> operators are studied so that better defensive products can be built to
> detect and block this class of tooling. AEGIS is that defensive product.
> Every component below is defensive in function: verify, diff, propose,
> record. Nothing in this pack executes against any target.

## Method and gate discipline

- Candidates were generated against the Phase 0 scaffold
  (`guard/planner`, `guard/workers`, `guard/state`, `guard/proxy`,
  `guard/approvals`) and the four inversions in `ARCHITECTURE.md`.
- Each candidate was synthesized to the engine's five deliverables
  (hypothesis, integration design, cognitive mechanism, feasibility,
  blueprint) and gated by JEV: **novelty .30, coherence .20, integration
  feasibility .20, redundancy-safety .15, evidence .15**. Pass bar:
  weighted ≥ 0.65 **and** novelty ≥ 0.60 **and** redundancy-safety ≥ 0.60.
- Bounded recursion applied as written: at most 3 adjustments per
  candidate, each materially changing the design and re-gated from
  scratch; a premise failure is not an adjustment — the candidate dies
  and its falsification is banked below.
- Verdicts are not softened. One candidate was killed on premise, one is
  held for a later phase, three passed only after a recorded adjustment.

## Gated candidate list

### C1 — Unified event-adapter set (planner intake) — PASS 0.761

Five adapters (SIEM/EDR webhook, deploy events, CVE feed, internal drift
events, proxy captures) behind the scaffold's `EventSource` interface,
all normalizing to `DefensiveEvent`. The design content is the *unified
envelope*: internal events (drift, proxy captures) and external events
(webhooks, feeds) enter the planner through one contract, so the
blast-radius budget sees every engagement identically regardless of
origin.

| N | C | F | R | E | Weighted |
|---|---|---|---|---|---|
| .62 | .90 | .85 | .80 | .70 | **0.761** |

Weak dimension: **novelty (.62)** — adapters are standard engineering;
the score rests entirely on the internal/external unification, and a
reviewer who finds that unification trivial should re-gate this lower.
Falsifier: if any two adapters require planner-side special-casing of
their payloads (i.e., normalization leaks), the unification claim fails
and C1 reduces to five unrelated pollers.

### C2 — Blast-radius classifier ruleset — PASS 0.741

A deterministic, fail-closed rule table extending the scaffold's
four-flag `classify()`: per-task-kind rules, reversibility *proven* by
the presence of a rollback body on the proposal (not asserted by the
requester), core-service effect derived from the asset graph (an asset
tagged core ⇒ any write to it is DISRUPTIVE), and an explicit
unclassifiable ⇒ DISRUPTIVE sink. No LLM in the classification path.

| N | C | F | R | E | Weighted |
|---|---|---|---|---|---|
| .60 | .88 | .80 | .85 | .65 | **0.741** |

Weak dimension: **novelty (.60, exactly at floor)** — policy-as-code
classifiers exist (OPA and peers); what is scored here is the
reversibility-proof binding to `Proposal.rollback_body`, not the rule
engine. Falsifier: a single task that writes state, lacks a rollback
body, and classifies below DISRUPTIVE kills the ruleset as designed.

### C9 — Defensive prompt set, template-constrained — HELD v1 → PASS v2 0.711 (1 role adjustment)

v1 proposed free-form defensive system prompts for the planner. Gate:
N .64, C .78, F .82, **R .58**, E .60 → weighted 0.695 but
redundancy-safety below the 0.60 floor → **HELD**. Mechanism: a
prompt-driven planner can *word* its way around the budget — the prompt
layer becomes a second, softer policy path beside C2, and the two can
disagree.

Adjustment (role): prompts are demoted from policy-holder to
*selector*. The planner's model may only choose among pre-classified
task templates (each template already carrying its C2 action class);
it cannot compose novel tasks. Prompts shape selection and evidence
summaries, never permissions. Re-gated from scratch:

| N | C | F | R | E | Weighted |
|---|---|---|---|---|---|
| .64 | .82 | .80 | .70 | .60 | **0.711** |

Weak dimension: **evidence (.60)** — no run data yet shows
template-constrained selection loses nothing important versus free-form
planning; Phase 1's first lab engagements are the test. Falsifier: a
defensive objective in the lab that no template can express and that
free-form planning demonstrably handles safely — that would reopen the
design, through the gate, not around it.

### C6 — CVE feed matcher — HELD v1 → PASS v2 0.742 (1 role adjustment)

v1 proposed a matcher that decides, from NVD version ranges, which CVE
items open `validate_patch_state` engagements. Gate: **N .55** (below
floor), C .84, F .86, R .78, E .66 → **HELD**. Mechanism: version-range
matching is commodity (VulnerableCode and peers exist — the collision
check is not clean), and worse, a matcher's "affected" verdict would be
treated as ground truth when it is only a nomination.

Adjustment (role): the matcher is demoted from judge to **nominator**.
It nominates candidate engagements with its evidence (feed item, range,
matched asset version string); the `cve_condition` verify check is the
judge — it observes the asset's actual reported version/config and only
its observation writes `patch_state`. Re-gated:

| N | C | F | R | E | Weighted |
|---|---|---|---|---|---|
| .61 | .86 | .84 | .80 | .66 | **0.742** |

Weak dimension: **evidence (.66)**. Falsifier: if, over the first lab
corpus, the nominator's precision is so low that verify workers spend
most cycles refuting nominations, the nominator is net-negative and
should be replaced by feed subscription filtering alone.

### C4 — Drift differ — PASS 0.764

Per-field comparators between `observations` and `baselines`, writing
`drift_events`: set-delta for ports, equality for certificate
fingerprints and config digests, a small state machine for
auth-boundary state, and per-CVE comparison for patch state. Matching
observations write nothing — silence is the designed output.

| N | C | F | R | E | Weighted |
|---|---|---|---|---|---|
| .60 | .90 | .88 | .82 | .70 | **0.764** |

Weak dimension: **evidence (.70)** — the differ is designed against the
Phase 0 scaffold schema, not yet against ARTEX's actual SQLite tables;
the Phase 1 import may force comparator changes where ARTEX's asset ids
or endpoint records differ in shape. Falsifier: a baseline field whose
live observations cannot be compared without semantic guesswork (free
-text banners are the known risk) — such a field must be dropped from
drift coverage, not fuzzy-matched.

### C3 — Verify-check set — HELD v1 → PASS v2 0.764 (1 role adjustment)

v1 proposed implementing the five scaffold checks (tls_config,
exposed_ports, auth_boundary, cve_condition, config_digest) as five
bespoke probes. Gate: **N .50** (below floor), C .82, F .90, R .76,
E .70 → **HELD**. Mechanism: five hand-written probes are commodity
scanner work, and each would invent its own output shape, pushing
translation cost onto the differ (C4).

Adjustment (role): the candidate is reframed from "five probes" to a
**spec→observation compiler**: each `CheckSpec` compiles to a probe
whose output is typed to exactly the one baseline field it feeds, in
the differ's comparison shape. The probes themselves stay thin
(VARIATOR chains in `variator-chains.md` supply most of the mechanics);
the design content is the typed seam. Re-gated:

| N | C | F | R | E | Weighted |
|---|---|---|---|---|---|
| .63 | .85 | .90 | .78 | .72 | **0.764** |

Weak dimension: **redundancy-safety (.78)** — a probe that over-collects
(full banner grabs, TLS vulnerability sub-checks) quietly widens the
verify toolkit past read-only-by-construction; each compiled check must
carry an explicit collection ceiling. Falsifier: any check whose
evidence cannot be produced without presenting credentials, delivering
a payload, or invoking a tool's exploit-shaped sub-mode fails the
toolkit's founding invariant and is removed, not patched.

### C5 — Approval-queue storage with hash-chained receipts — PASS 0.781

SQLite storage for the approval queue (Phase 3 semantics, Phase 1
storage): pending proposals, receipts, and a hash chain over receipts —
each receipt embeds the hash of the previous one, transplanted from
REVENANT's receipt discipline — so the approval record is tamper-evident:
rewriting history breaks the chain. Receipt ids write back onto
proposals and into the asset graph, as the scaffold's `queue.py`
contract requires.

| N | C | F | R | E | Weighted |
|---|---|---|---|---|---|
| .66 | .88 | .85 | .90 | .68 | **0.781** |

Weak dimension: **evidence (.68)**. Falsifier: if receipt verification
cannot be performed from the stored data alone (e.g., a field needed
for the hash lives only in memory), the tamper-evidence claim fails and
the chain is decoration.

## Killed and held — banked, not buried

### C7 — Automatic baseline bootstrap — KILLED (premise failure)

Proposal: let the differ promote repeatedly-observed state to baseline
automatically after N consistent observations, to spare humans the
initial baseline-setting work.

**Why it dies:** its premise contradicts the architecture's load-bearing
invariant — *"the system never silently promotes observed state to
baseline; that would launder drift into approval."* An attacker (or a
slow misconfiguration) that persists for N observation cycles would be
promoted to known-good, and every subsequent drift check would certify
the compromised state. This is a premise failure, not a parameter
problem: no value of N fixes it, because persistence is exactly what
both legitimate change and patient compromise look like. Per the
recursion rule it is not adjusted; it dies here.

**Banked falsification:** automatic promotion is unsound under an
adversary who can out-wait the promotion window — which is the entire
threat model of a drift detector. The legitimate need underneath it
(cheaper baseline setting) is already served by the existing design:
baseline changes as human-approved proposals through the queue. No new
candidate is required.

### C8 — Proxy signature synthesis — HELD for Phase 4 (0.592)

Clustering captured probing pairs into candidate WAF/rate-limit/
detection rules. Gate: N .72, C .70, **F .45**, R .62, **E .35** →
weighted **0.592**, below the bar. The failure is sequencing, not
concept: feasibility and evidence depend on a deployed proxy position
and a real capture corpus, neither of which exists before Phase 4.
No adjustment attempted — there is no design change that manufactures
the missing corpus. Release condition: a honeypot-segment proxy
deployment with a captured probing corpus, at which point C8 re-enters
at synthesis and is re-gated from scratch.

## Build order — per-batch units (each is one approval)

Sequenced by dependency: policy before intake, intake before
verification, state before execution paths. No batch imports ARTEX code
except where stated; the ARTEX base import itself is the owner's
separate decision and is Batch 0 in everything but name.

| Batch | Contents | Depends on |
|---|---|---|
| **B1** | C2 classifier ruleset + C9v2 template registry (task templates with pre-assigned action classes). Pure policy; no network code, no ARTEX import. | — |
| **B2** | C1 event adapters: webhook receiver, deploy-event adapter, drift-event and proxy-capture intake (internal sources first). CVE intake stubbed to the C6 nominator interface. | B1 |
| **B3** | C6v2 CVE nominator: feed poller, range matcher, nomination records with evidence. Writes nominations only — never `patch_state`. | B2 |
| **B4** | C4 drift differ against the Phase 0 schema, with per-field comparators and the silent-on-match rule. Runs against scaffold tables; re-pointed at ARTEX tables after the base import. | — (parallel with B2/B3) |
| **B5** | C3v2 verify-check set: the five checks as spec→observation compilers, collection ceilings stated per check, mechanics per `variator-chains.md`. Lab assets only. | B4 |
| **B6** | C5 approval-queue storage: SQLite schema, receipt hash chain, receipt write-back onto proposals. Storage only — the execution path stays Phase 3. | B1 |

Explicitly **not** in Phase 1: ARTEX base import (owner's call,
separately), remediation *execution* of any kind, proxy deployment or
signature synthesis (C8, Phase 4), baseline auto-promotion in any form
(C7, killed).

## What this pack does not claim

- No score above is evidence about ARTEX's codebase; the base has not
  been read for this pass. Where a candidate's feasibility assumes the
  scaffold's shapes (C4 especially), that assumption is named as its
  weak dimension.
- Passing the gate certifies a candidate is worth the owner's decision.
  It authorizes nothing by itself.
