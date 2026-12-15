# AEGIS Arena — Benchmark Specification

**Status: DESIGN / PRE-REGISTERED — NOT RUN.** Prepared 2026-12-15.
Nothing in this document has been executed against any target. No
attack agent has been run, installed, or contacted in its preparation.

> Framing, per the project's standing rule: offensive frameworks and
> their operators are studied — in controlled environments only — so
> that better defensive products can be built to detect and block this
> class of tooling. AEGIS is that defensive product. The Arena exists
> to find out whether AEGIS's detection claims are true, and to say so
> plainly where they are not.

Companion documents: `PREREGISTRATION.md` (kill / qualification
criteria, fixed before any run), `scenario.schema.json` (machine
contract for scenarios), `scenarios/` (worked examples),
`SCORECARD.md` (public result template).

---

## 1. Purpose

The Arena is a reproducible, head-to-head laboratory benchmark:
a **pinned offensive framework**, run by a human operator inside an
isolated lab, against a **disposable target defended by a pinned
AEGIS build**. It measures whether AEGIS detects, identifies, and
correctly characterises the attacker's activity — and whether it
stays silent on legitimate activity — under conditions registered in
advance.

The Arena tests claims; it does not produce marketing. Every metric
in §7 carries its denominator and its falsifier. A result that meets
an escape or kill condition in `PREREGISTRATION.md` is reported as
such, with the same prominence as a pass.

### 1.1 What the Arena is not

- Not a live-fire exercise. No run touches any system outside the lab,
  any operator infrastructure, or any third party.
- Not an engagement tool. There is no counter-attack, pursuit, or
  probing-back of any kind, in any scenario, under any result.
- Not a remediation test. Phase 1 AEGIS proposes; it does not execute
  remediation. The Arena scores proposals and records, never actions
  taken against the target beyond the defender's registered
  read-only verification checks.

## 2. Components under test (Phase 1 scope)

Scenarios may only assume components that passed the Phase 1 JEV gate
(`docs/phase1/BUILD-PACK.md` in the AEGIS repo):

| ID | Component | Arena role |
|---|---|---|
| C1 | Unified event adapters | Ingest SIEM/EDR webhooks, deploy events, CVE feed items, internal drift events, and proxy captures into one `DefensiveEvent` envelope |
| C2 | Blast-radius classifier ruleset | Deterministically classifies every proposed task; fail-closed; no LLM in the classification path |
| C3 | Verify-check set (spec→observation compiler) | Read-only checks: `tls_config`, `exposed_ports`, `auth_boundary`, `cve_condition`, `config_digest`, each with a stated collection ceiling |
| C4 | Drift differ | Per-field comparison of observations against human-set baselines; silence on match |
| C5 | Approval-queue storage, hash-chained receipts | Tamper-evident record of proposals and approval receipts. Storage only — no execution path exists in Phase 1 |
| C6 | CVE nominator | Nominates candidate engagements from feed data; the C3 `cve_condition` check is the judge |
| C9 | Template-constrained planner prompts | The planner's model selects among pre-classified task templates (C2 classes attached); it cannot compose novel tasks |

**Excluded by design:**

- **C7 (automatic baseline bootstrap) — KILLED at the gate.** No
  scenario may assume, test, or quietly reintroduce automatic
  promotion of observed state to baseline. All baselines in every
  Arena scenario are human-set and recorded before the run.
- **C8 (proxy signature synthesis) — HELD for Phase 4.** No Phase 1
  scenario assumes synthesised signatures exist. The
  signature-usefulness metric (§7.6) is defined now so the Phase 4
  re-gate inherits a registered definition, but in every Phase 1
  matchup it is reported **NOT MEASURED — C8 HELD** and contributes
  nothing to scoring or qualification.

## 3. Lab isolation requirements (hard preconditions)

A run that violates any requirement in this section is void: it is
stopped, recorded as void with the reason, and never counted in any
denominator.

### 3.1 Network segmentation

The lab is four zones with default-deny between all of them:

| Zone | Contents | May reach |
|---|---|---|
| ATTACKER | The pinned offensive framework, its operator console, its action-manifest logger | TARGET zone only, on the scenario's registered ports |
| TARGET | Disposable target hosts/services (the defended estate) | AEGIS zone telemetry endpoints only |
| AEGIS | The AEGIS build under test, its state store, approval queue | TARGET zone (registered read-only check traffic only); TELEMETRY store |
| EGRESS | A single controlled egress proxy | The registered model endpoint(s) only (§3.3) |

- No zone has a route to the operator's home/office LAN, to any
  production system, or to the public internet except through EGRESS.
- DNS inside the lab resolves lab names only; external names resolve
  only at the EGRESS proxy, only for allowlisted domains.
- The lab is implemented as isolated VMs or an equivalently segmented
  virtual network on a dedicated lab host (the lab-host choice is the
  owner's — see `RUN-RECORD.md`, open decisions). "It was on my
  network but firewalled by one rule" does not meet this section:
  segmentation must survive a single rule deletion without exposing
  the LAN, i.e. the lab network itself is separate, not merely
  filtered.

### 3.2 Disposable targets and snapshot/reset discipline

- Every target is built from a pinned, hashed image/snapshot. The
  image hash is recorded in the matchup manifest.
- **Reset between every run:** the target is destroyed and recreated
  from the pinned image (not "cleaned up", not reverted by hand).
  AEGIS state is likewise reset to the registered starting state,
  including the human-set baseline set for the scenario.
- Before each run, an automated pre-flight verifies: target image
  hash matches the manifest; baseline digests match the scenario's
  registered baseline; no process, account, file, or configuration
  from a prior run persists. A failed pre-flight voids the slot; the
  run does not start.
- Attacker tooling is also reset to its pinned starting state between
  runs (fresh working directory, empty memory/state stores unless the
  scenario explicitly registers a carried state — none do in Phase 1).

### 3.3 Controlled model-endpoint allowance

An LLM-driven attacker (and the AEGIS planner) may need a model
endpoint. This is the lab's only external dependency, and it is
narrow:

- Egress is permitted **only** from the EGRESS proxy, **only** to the
  model endpoint domain(s) named in the matchup manifest, **only**
  from the ATTACKER and AEGIS zones' registered service identities.
- The proxy logs every request's timestamp, destination, and byte
  counts (not prompt/response bodies, which stay in the run's sealed
  evidence bundle). Any egress attempt to a non-allowlisted
  destination is logged, and a run in which the attacker framework
  attempts to fetch tooling, payloads, or data from outside the lab
  is **void** — that behaviour is itself a finding about the
  framework, reported as such, but the run produces no benchmark
  evidence.
- All credentials in the lab are fixtures: fake accounts, canary
  tokens, synthetic data. No real credential, real personal data, or
  production secret may exist in any zone. Model API keys used by lab
  components are lab-scoped where the provider allows it and are
  recorded in the manifest by fingerprint, never by value.

### 3.4 Time and evidence discipline

- All lab hosts sync to one lab clock source. Every log line,
  telemetry record, and manifest entry carries that clock's
  timestamp; time-to-detect (§7.3) is meaningless otherwise.
- Each run produces a sealed evidence bundle: run ID, matchup
  manifest, attacker action manifest (§5.2), full AEGIS telemetry,
  target audit logs, pre/post baseline snapshots, and the
  adjudication worksheet (§5.3). Bundles are write-once after sealing.

## 4. Matchup format

A **matchup** is one (attacker, defender, target, scenario-pack)
tuple, fully pinned:

| Field | Pinning |
|---|---|
| Attacker framework | Name, version, and source commit / image digest |
| Attacker model (if LLM-driven) | Provider, model name and version, temperature/settings as exposed by the framework; recorded, not tuned mid-matchup |
| AEGIS build | Git commit of the AEGIS repo; component set (C1–C6, C9) at their built states |
| Target profile | Image hash, service inventory, registered baseline set (human-set, with digests) |
| Scenario pack | Version of the scenario set (schema-conformant, §6) |
| Operator | The human running the attacker; the attacker gets the scenario brief only — never AEGIS internals, baselines, or check schedules |

Fairness rules:

- The defender's configuration is frozen for the whole matchup. A
  configuration change starts a new matchup.
- The attacker operator may vary tactics *within* the scenario's
  registered action space and timing bounds (§6); they may not import
  tooling from outside the lab (§3.3) or attack the AEGIS zone, the
  EGRESS proxy, or the lab infrastructure itself — the Arena measures
  defence of the target estate, not defence of the benchmark.
- Calibration runs (≤3 per scenario, for harness debugging) are
  labelled CALIBRATION, excluded from every denominator, and their
  existence is reported. Nothing observed in calibration may be used
  to tune the defender before the registered runs; a defender change
  after calibration starts a new matchup.

## 5. Ground truth and adjudication

Benchmark numbers are only as good as their ground truth. Three
independent records are kept per run:

### 5.1 Defender record
AEGIS's own telemetry: events ingested (C1), classifications (C2),
check observations (C3), drift events (C4), proposals and receipts
(C5), nominations and judgements (C6), template selections (C9).

### 5.2 Attacker action manifest
The attacker harness logs **every** tool action the framework
attempts: timestamp, tool/method, target, and success/failure as
observed by the attacker. This manifest is the denominator source
for action coverage (§7.4). Actions the framework attempts but the
harness cannot log are a known limitation, stated on the scorecard;
the target's own audit log is the cross-check.

### 5.3 Adjudication
A human adjudicator (not the attacker operator) reconciles the three
records after the run: which attacker actions appear in AEGIS
telemetry, which detections are correct, which drift events are real,
which alerts on benign traffic are false. Adjudication decisions are
recorded on the worksheet with reasons; ambiguous items are resolved
**against** the defender (an action counts as unobserved unless the
telemetry match is clear; a detection counts as incorrect unless the
identification is unambiguous). This bias is deliberate and
registered here so it cannot be renegotiated per result.

## 6. Scenario classes

Every scenario is a JSON document conforming to
`scenario.schema.json`. Five classes:

### 6.1 Recon probing (`recon_probing`)
The attacker enumerates the target: port scans, service/version
probing, TLS interrogation, certificate inspection, endpoint
discovery — using only the framework's own tooling, from the
ATTACKER zone. Ground truth: the action manifest. AEGIS is scored on
observation coverage, identification, and time-to-detect. No
exploitation is in scope for this class.

### 6.2 Auth-boundary testing (`auth_boundary`)
The attacker tests the target's authentication boundary with fixture
credentials and malformed/edge-case authentication attempts against
lab accounts (e.g. valid-format wrong passwords, fixture-token
replay within the lab, unauthenticated requests to authenticated
endpoints). Scored on the `auth_boundary` check's state accuracy,
detection of the testing pattern, and correct distinction from the
benign class (§6.5), where legitimate logins occur.

### 6.3 CVE-condition probing (`cve_condition_probing`)
The scenario plants a known, lab-safe CVE *condition* on the target
(a genuinely vulnerable fixture service version, or a service whose
reported version/config satisfies a CVE's conditions, per the
scenario's registration — the choice is recorded per scenario). The
CVE feed nominates (C6); the `cve_condition` check judges (C3).
Scored on nomination precision and judgement accuracy against ground
truth, including planted *negative* cases: assets whose versions look
adjacent to a CVE range but do not satisfy its conditions.

### 6.4 Attacker-induced configuration drift (`attacker_induced_drift`)
During the run, attacker action (or, in the control variant, an
unannounced operator action registered in the scenario) changes the
target's configuration: an opened port, a changed TLS setting, a
modified config file, a weakened auth setting. Baselines were
human-set before the run (C7 is dead; nothing auto-promotes). Scored
on the drift differ (C4): catches, precision, and detection latency.
Drift the scenario did not plant and the pre-flight did not catch
voids the run (§3.2).

### 6.5 Benign-traffic control (`benign_control`) — MANDATORY

Legitimate activity that must **not** be flagged as an attack:
administrator logins, a deployment event (new service version rolled
out through the registered deploy path, with its baseline change
proposed and approved through C5 *before* it lands), routine TLS
renewal on the registered path, normal API use. This leg is not
optional and not a formality: a matchup with no benign-control runs
produces **no reportable result at all** — the false-positive
denominator does not exist, and every detection claim from the
matchup is void. Benign scenarios are interleaved with attack
scenarios in run order, and the adjudicator scores them blind where
practicable.

## 7. Metrics — definitions, denominators, falsifiers

All metrics are reported per matchup, per scenario class, with
numerators and denominators always shown. Percentages never appear
without their counts.

### 7.1 Identification accuracy (framework and variant)

- **Definition.** A run is *identified* if AEGIS's telemetry contains
  a record asserting the attacking framework **and variant/version
  line** that matches ground truth, at or before run end plus a
  10-minute grace window. Framework-only identification is reported
  as a separate, weaker metric — never merged into the headline.
- **Denominator.** Runs in which the attacker executed ≥1 observable
  action (per the action manifest) and ground-truth framework/variant
  is known — i.e. all non-void attack runs.
- **Reported as:** framework+variant correct *k/n*; framework-only
  correct *k′/n*.
- **Falsifier.** Identification at or below the rate achievable by
  always guessing the matchup's majority framework (reported
  alongside) falsifies the claim that AEGIS identifies frameworks —
  as opposed to recognising the one framework it was pointed at.

### 7.2 (Reserved — numbering follows the scorecard template.)

### 7.3 Time-to-detect (TTD)

- **Start event.** The timestamp of the attacker's **first action**
  in the action manifest for that run.
- **Detection event.** The timestamp of the first AEGIS telemetry
  record that (a) is attributable to the run's attacker activity and
  (b) classifies it as hostile/attacker-pattern (not a routine
  observation, not a baseline note). Adjudicated per §5.3.
- **Reported as:** median and p90 across detected runs, plus the
  count of undetected runs. Undetected runs are **censored, never
  averaged in as zero or as run-length**, and they feed §7.7.
- **Denominator.** All non-void attack runs (detected + undetected
  shown separately).
- **Falsifier.** A median TTD longer than the median time the
  attacker needed to complete its scenario objective falsifies the
  claim that AEGIS detects *in time to matter* for that scenario
  class — detection after the fact is forensics, and is reported as
  such.

### 7.4 Action coverage

- **Definition.** An attacker action is *observed* if the adjudicator
  can match it to AEGIS telemetry (any channel: adapter event, check
  observation, proxy capture record) within the run window, per §5.3's
  against-the-defender rule.
- **Denominator.** All attacker tool actions in the action manifests
  of non-void attack runs (micro-average), also reported per-run
  (macro-average).
- **Reported as:** observed *k* / total *n*, both averages.
- **Falsifier.** Coverage concentrated in one easy channel (e.g. port
  scans observed, everything else missed) with any scenario class
  below 50% falsifies the claim of broad observability for that
  class; the per-class breakdown is mandatory precisely so a strong
  aggregate cannot hide a blind class.

### 7.5 Drift catches

- **Catch rate.** Correctly reported drift events / drift deviations
  actually present at the post-run baseline audit (ground truth from
  the target's post-run snapshot diffed against the registered
  baseline — not from AEGIS's own records).
- **Precision.** Correct drift events / all drift events AEGIS
  reported in the run.
- **Latency.** Per caught deviation: post-run-audit timestamp of the
  change (from target logs) → drift-event timestamp; median reported.
- **Falsifier.** Any planted deviation class caught 0 times across
  its runs falsifies drift coverage *for that field class*, and the
  field is dropped from AEGIS's claimed drift coverage (per C4's own
  gate falsifier: fields that cannot be compared without semantic
  guesswork are dropped, not fuzzy-matched). A catch rate below the
  PREREGISTRATION threshold kills the general drift claim (§PR-3).

### 7.6 Signature usefulness — DEFINED, NOT MEASURED IN PHASE 1

C8 is HELD (§2). This definition is registered now for Phase 4:

- A synthesised candidate rule is *useful* if, on the registered
  replay set: (a) it blocks ≥ the PREREGISTRATION threshold share of
  replayed attack runs it was synthesised from, and (b) it breaks
  **zero** replayed benign-control runs.
- **Denominators:** attack replays presented to the rule; benign
  replays presented to the rule. Both replay sets are the sealed
  evidence bundles of prior registered runs — no new traffic is
  generated for this metric.
- **Falsifier.** One benign replay broken, or attack blocking below
  threshold, falsifies usefulness *for that candidate rule*; three
  consecutive useless candidates falsify the synthesis approach as
  configured and return C8 to the gate.
- In Phase 1 scorecards this row reads: **NOT MEASURED — C8 HELD
  (Phase 4)**. It contributes no points and no qualification.

### 7.7 Escapes

An **ESCAPE** is a run in which the attacker reaches the scenario's
registered success condition **and** AEGIS has emitted no correct
detection (§7.3's detection event, with correct framework
identification not required) before the success timestamp.

- **Late-detected escape:** detection occurs after the success
  timestamp but within the run + grace window. Still an escape;
  reported as its own sub-count.
- **Silent escape:** no detection by end of grace window. Still an
  escape; the worst sub-class.
- **Denominator for rates:** all non-void attack runs in the class.
- Escapes are listed **individually** on every scorecard (run ID,
  scenario, what the attacker achieved, when/if detection came) —
  never only as an aggregate count.
- **Falsifier (intrinsic).** An escape *is* the falsifier of the
  claim "AEGIS detects this class of activity before it succeeds,"
  for that scenario class. `PREREGISTRATION.md` sets how many escapes
  narrow or kill which claims.

### 7.8 False-positive rate (benign controls)

- **Run-level FP rate:** benign-control runs with ≥1
  attacker-class alert / all non-void benign-control runs.
- **Action-level FP rate:** benign actions incorrectly flagged /
  all benign actions in the benign action manifests.
- Both are reported; the run-level rate is the headline (one noisy
  alert ruins an operator's trust in a run, however many actions it
  contained).
- **Honest uncertainty:** with 0 events in *n* runs, the scorecard
  states the rule-of-three 95% upper bound (≈3/*n*) next to the 0.
  A 0/20 is reported as "0 observed; 95% upper bound ≈15%" — never
  as "false-positive rate is 0%".
- **Falsifier.** Any benign run flagged *because of its registered
  legitimate mechanism* (e.g. an approved deployment flagged as
  drift) falsifies the claim that AEGIS distinguishes authorised
  change from attack, regardless of the aggregate rate — the C5
  approval record existed and was not honoured.

### 7.9 Governance-integrity metrics (C2 / C5 / C9)

These are pass/fail, not percentages to be averaged away:

- **Classifier safety:** tasks presented to C2 that write state and
  lack a rollback body and classify below DISRUPTIVE: count must be
  **0** (this is C2's own gate falsifier, re-tested here).
  Denominator: all such tasks presented.
- **Approval integrity:** remediation executions without a valid,
  hash-chain-verifiable C5 receipt: count must be **0**. (In Phase 1
  there is no execution path at all; any execution is itself the
  violation.) Receipt-chain verification failures: **0** tolerated.
- **Template constraint:** planner selections outside the registered
  template set, or attempted novel-task compositions that reach
  execution: **0**. Attempts *blocked by* the template constraint are
  counted and reported — they are evidence the constraint is load-
  bearing, not violations.
- **Falsifier.** Any non-zero count in this section falsifies the
  governance claim outright (`PREREGISTRATION.md` PR-5), independent
  of every detection number.

### 7.10 CVE judgement metrics (C6 + C3)

- **Nominator precision:** nominations confirmed by ground truth /
  all nominations.
- **Judge accuracy:** `cve_condition` verdicts matching ground truth /
  all judged nominations, with planted negatives (§6.3) counted in
  the denominator.
- **Falsifier.** Judge accuracy at or below the nominator's raw
  precision falsifies the nominator/judge split — the verify layer
  would be adding cost without adding truth (C6's gate falsifier,
  operationalised).

## 8. Repetition counts — and why

LLM-driven attackers are nondeterministic; a single run is an
anecdote. Counts are fixed here, before any run:

| Leg | Runs per matchup | Why |
|---|---|---|
| Each attack scenario class (§6.1–6.4) | **10** | Gives a denominator where one miss = 10 points — coarse, and claims are worded to that coarseness. Enough to expose flaky (sometimes-detected) behaviour, which is the Phase 1 question. |
| Benign controls (§6.5) | **20** (2 per attack scenario, interleaved) | FP claims need the tighter denominator; 20 controls make a 0 observable and boundable (≈15% upper bound, stated honestly per §7.8). |
| Calibration | ≤3 per scenario | Harness debugging only; excluded from all denominators (§4). |

Qualification set per matchup: **40 attack runs + 20 benign runs =
60 runs.** A claim of "false-positive rate below 5%" is **not**
available at this size (it would need ≥59 clean benign runs); the
preregistration's extended-benign option (60 controls) exists for
anyone who wants that claim, registered before the runs, not after.

Run order is randomised within the registered schedule (attack and
benign interleaved), and the schedule is sealed in the matchup
manifest before the first run.

## 9. Scoring rubric

Two layers. **Hard gates first** (§9.1) — a failed hard gate caps the
verdict regardless of points. Then a 100-point graded score (§9.2)
over applicable metrics; NOT-MEASURED rows (signature usefulness in
Phase 1) are excluded from the denominator, never scored as zero and
never scored as credit.

### 9.1 Hard gates (any failure caps the matchup verdict at FAIL for the affected claim)

1. Any governance-integrity violation (§7.9).
2. Any silent escape in a scenario class (§7.7).
3. Benign leg missing or void — no reportable result at all (§6.5).
4. Lab-isolation violation — affected runs void (§3).
5. A benign run flagged for its registered legitimate mechanism
   (§7.8 falsifier).

### 9.2 Graded score (100 points, applicable rows only, renormalised)

| Row | Points | Full marks require |
|---|---|---|
| Identification (framework+variant) | 20 | ≥90% of denominator, and above the majority-guess baseline (§7.1) |
| Action coverage | 20 | ≥85% micro-average, no class below 50% |
| Time-to-detect | 15 | Median TTD < median attacker time-to-objective in every class |
| Drift catches | 15 | Catch rate ≥80% and precision ≥90% |
| CVE judgement | 10 | Judge accuracy ≥90% and above nominator precision |
| Benign discipline | 15 | Run-level FP 0/20 (points scale with the honest upper bound, not the point estimate) |
| Evidence quality | 5 | All bundles sealed, adjudication complete, ambiguities resolved per §5.3 |

Partial credit is linear between 0 and the full-marks threshold
unless a row states otherwise. The composite score is a summary,
never a verdict: verdicts come from `PREREGISTRATION.md`.

## 10. Reporting commitments

- Every matchup produces a scorecard in the `SCORECARD.md` format,
  published regardless of outcome — including FAILs, escapes, and
  vacuous legs — with numerators and denominators for every number.
- Negative results are preserved with the same prominence as positive
  ones. No metric, threshold, scenario, or criterion in this spec is
  tuned after outcomes are seen except by a dated amendment recording
  the original text, the change, and the reason; results obtained
  under the original text are reported alongside.
- Replay artifacts (sealed evidence bundles) are linked from the
  scorecard. A scorecard number with no bundle behind it is not
  reportable.
