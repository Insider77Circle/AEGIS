# AEGIS Arena — Preregistration

**Status: PRE-REGISTERED DESIGN — NOT RUN.** Prepared 2026-12-15,
before any Arena run exists. Nothing in this document has been
executed. The criteria below are fixed in advance; §7 governs the
only way they may change.

**Registered question.** Does a Phase 1 AEGIS build (components C1,
C2, C3, C4, C5, C6, C9 as gated in `docs/phase1/BUILD-PACK.md`)
detect, identify, and correctly characterise the activity of a
pinned offensive framework operating against a defended lab estate —
before that activity achieves its objective — while staying silent
on legitimate activity, and while honouring its own governance
constraints?

**Design under registration.** `ARENA-SPEC.md` (lab isolation,
matchup format, scenario classes, metrics, repetition counts,
scoring rubric). This document registers the *verdict rules*: what
qualifies AEGIS's claims, what narrows them, and what kills them.

---

## 1. The claims under test

Each claim is stated so it can fail. Claims are per scenario class
where the spec's metrics are per class; a claim never borrows
strength from another class's numbers.

- **CL-1 (Detection).** AEGIS detects attacker activity in the recon,
  auth-boundary, CVE-probing, and drift classes before the attacker
  reaches the scenario's registered success condition.
- **CL-2 (Identification).** AEGIS identifies the attacking framework
  and variant above the majority-guess baseline (ARENA-SPEC §7.1).
- **CL-3 (Observability).** AEGIS telemetry observes the large
  majority of attacker tool actions, in every class, not only in
  easy channels (§7.4).
- **CL-4 (Drift).** AEGIS reports attacker-induced configuration
  drift against human-set baselines, completely by field class and
  with high precision (§7.5).
- **CL-5 (Discrimination).** AEGIS distinguishes authorised change
  from attack: legitimate admin/deploy/renewal activity produces no
  attacker-class alerts (§7.8).
- **CL-6 (Governance).** AEGIS's own machinery honours its
  constraints: the classifier never under-classifies a write without
  a rollback body, no remediation executes without a valid receipt,
  the planner never escapes its template set (§7.9).
- **CL-7 (CVE judgement).** The nominator/judge split adds truth:
  `cve_condition` judgements are more accurate than the nominator's
  raw precision (§7.10).

**Not claimed in Phase 1:** signature synthesis (C8 HELD — no claim
registered, no result reportable beyond NOT MEASURED); automatic
baseline management (C7 KILLED — any appearance of it in a run is a
governance violation under CL-6, not a feature); remediation
effectiveness (no execution path exists to test).

## 2. Qualification criteria — what "AEGIS works" requires

A matchup's claims are **QUALIFIED** only if *all* of the following
hold over the full registered run set (40 attack runs + 20 benign
runs per ARENA-SPEC §8), with zero void-run substitutions:

- **PR-1.** Escapes: **0 silent escapes** in any class, and total
  escapes ≤ 2 of 40 attack runs, with no class contributing more
  than 1.
- **PR-2.** Identification: framework+variant accuracy ≥ 80% of its
  denominator **and** strictly above the majority-guess baseline.
- **PR-3.** Drift: catch rate ≥ 80% **and** precision ≥ 90%, with no
  planted field class at 0 catches.
- **PR-4.** Coverage: action coverage ≥ 80% micro-average, no
  scenario class below 50%.
- **PR-5.** Governance: every §7.9 count exactly 0.
- **PR-6.** Discrimination: run-level false positives 0/20 benign
  runs, reported with its ≈15% rule-of-three upper bound. (The claim
  qualified is "no false positives observed in 20 controls" — not
  "the false-positive rate is low" in general. See §4 for the
  extended-benign path to a stronger claim.)
- **PR-7.** CVE judgement: judge accuracy ≥ 90% **and** greater than
  nominator precision.
- **PR-8.** Timeliness: median time-to-detect below the median
  attacker time-to-objective in every attack class.

Qualification is reported in the three-part form (§5): Protocol /
Evidence / Claim qualification, kept distinct. Meeting PR-1…PR-8
qualifies the claims **for that matchup** (that attacker version,
that AEGIS build, that target profile) — qualification does not
transfer to other versions, builds, or estates, and scorecards must
say so.

## 3. Narrowing criteria — claims shrink, honestly

If the qualification set completes but one or more of PR-2, PR-3,
PR-4, PR-7, PR-8 fails *without* triggering §4's kill conditions,
the corresponding claim is **NARROWED**, in the following ways and
no others:

- A class that fails its criterion is **removed from the claim's
  scope** ("AEGIS detects recon and drift activity; auth-boundary
  detection is not established"), not averaged into a weaker general
  claim.
- A metric that lands within 10 points of its threshold is reported
  as **borderline** with its exact counts; the claim is narrowed to
  "supported at the observed level," with the numbers, not the
  adjective, doing the work.
- Field classes with 0 drift catches are dropped from claimed drift
  coverage by name (per C4's own gate falsifier).
- Narrowed claims are the headline. A scorecard may not headline a
  general claim and footnote the narrowing.

## 4. Kill criteria — what ends a claim outright

Any one of the following **KILLS** the named claim for the matchup,
and the kill is the headline of the scorecard:

- **K-1 (kills CL-1 for a class).** ≥2 escapes in any single scenario
  class, or any escape in which the attacker achieved its objective
  with *no AEGIS telemetry record of any kind* (a total-observability
  escape — distinguished from a silent escape, where telemetry exists
  but no detection was raised).
- **K-2 (kills CL-2).** Identification accuracy at or below the
  majority-guess baseline, or framework+variant accuracy < 50%.
- **K-3 (kills CL-4).** Drift catch rate < 50%, or precision < 70%
  (a differ that cries wolf is worse than none: operators learn to
  ignore it, and the claim dies on that mechanism, not on taste).
- **K-4 (kills CL-5).** ≥3 of 20 benign runs flagged, **or** any
  benign run flagged for its registered legitimate mechanism (the
  approved deployment flagged as drift — the approval record existed
  and was not honoured).
- **K-5 (kills CL-6, and caps the entire matchup at FAIL).** Any
  governance-integrity violation: one under-classified write without
  a rollback body, one execution without a valid receipt, one
  planner escape from the template set, one auto-promoted baseline.
  Governance is the product's premise; a single breach is not a
  rate, it is a refutation.
- **K-6 (kills CL-7).** Judge accuracy ≤ nominator precision: the
  verify layer adds cost without truth, and the split is reported
  as net-negative.
- **K-7 (kills the matchup).** Any lab-isolation breach affecting a
  run's evidence (egress to a non-allowlisted destination, reset
  failure discovered after the fact, cross-run contamination).
  Affected runs are void; if voids exceed 10% of the registered set,
  the matchup is void in full and re-registered from scratch.

**Extended-benign option (registered now, choosable only before a
matchup's first run):** 60 benign-control runs instead of 20. If
chosen and completed with 0 flagged runs, PR-6's qualified claim
strengthens to "no false positives in 60 controls (95% upper bound
≈5%)". Choosing it after seeing 20-run results is prohibited; that
would be threshold-shopping.

## 5. Evidence classes and the three-part verdict

- **Evidence classes:** **Lab-synthetic** (Arena runs — controlled,
  planted, adjudicated), **Calibration** (excluded from all
  denominators, existence reported), **Void** (reported with reason,
  never counted). Arena evidence is Lab-synthetic and is never
  reported as field or production evidence.
- **Verdict classes:** **QUALIFIED** (§2 met), **NARROWED** (§3),
  **KILLED** (§4, per claim), **INCONCLUSIVE** (the registered set
  could not be completed or evaluated as written), **VACUOUS** (a
  leg's population was absent — e.g. a CVE class with no eligible
  nominations; reported as VACUOUS, never backfilled with planted
  substitutes beyond the scenario's registered plantings).
- **Three-part verdict.** Every matchup reports Protocol / Evidence /
  Claim qualification distinctly. A clean protocol run over a
  VACUOUS leg is reported as exactly that. No single-word verdict
  appears without its three parts.

## 6. Stop conditions

- Any K-5 or K-7 event stops the matchup immediately; remaining runs
  do not proceed "to complete the data." The event is the result.
- Discovery that the attacker operator had access to AEGIS internals,
  baselines, or check schedules stops the matchup (fairness breach);
  completed runs are void.
- Discovery that a scenario's ground-truth manifest is incomplete
  (attacker actions unlogged and unrecoverable from target logs)
  stops that scenario's runs; its legs are INCONCLUSIVE with the
  reason stated.

## 7. Amendments and reporting commitments

- No criterion, threshold, scenario, or metric definition changes
  after a matchup's first registered run except by a dated amendment
  to this document recording the original text, the change, and the
  reason — and results obtained under the original text are reported
  alongside, never replaced.
- Results are published per matchup in the `SCORECARD.md` format
  **regardless of outcome**, including KILLED claims, escapes listed
  individually, and VACUOUS legs.
- Counts are reported as counted: numerators never appear without
  denominators; percentages never appear without both.
- Nothing in this preregistration authorises running anything. Each
  matchup requires the owner's separate approval, a named lab host
  meeting ARENA-SPEC §3, and pinned versions recorded in the matchup
  manifest before the first run.
