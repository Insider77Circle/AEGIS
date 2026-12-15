# AEGIS Arena — Scorecard Template

> Copy this file per matchup, fill every field, publish regardless of
> outcome. A field that does not apply is marked NOT MEASURED or
> VACUOUS with the reason — never deleted, never left blank.
>
> Standing framing: *AEGIS studies offensive AI frameworks in
> controlled environments to build better defensive products that
> detect and block this class of tooling. Every result below comes
> from an isolated lab, against disposable targets, with no external
> engagement of any kind.*

---

## Matchup

| Field | Value |
|---|---|
| Attacker framework | `<name>` |
| Attacker version / source pin | `<version>` / `<commit or image digest>` |
| Attacker model (if LLM-driven) | `<provider / model / version / settings>` |
| AEGIS build | `<git commit>` |
| Components under test | C1 · C2 · C3 · C4 · C5 · C6 · C9 |
| Target profile / image hash | `<profile>` / `<sha256>` |
| Scenario pack version | `<version>` |
| Lab | `<segmentation summary; egress: model endpoint only / none>` |
| Runs | `<attack runs completed>/<registered>` attack · `<benign completed>/<registered>` benign · `<void count>` void (reasons in appendix) · `<calibration count>` calibration (excluded from all metrics) |

## Headline verdict

**Protocol:** `<PASS / FAIL — were the registered procedures followed?>`
**Evidence:** `<STRONG / LIMITED / VACUOUS legs named>`
**Claim qualification:** `<QUALIFIED / NARROWED (claims named) / KILLED (claims named)>`

`<One plain-English paragraph: what AEGIS did well, what it missed,
what this result does and does not establish. Written for a
10-second scan; the tables below are the evidence.>`

## Metrics (numerators and denominators always shown)

| Metric | Result | Denominator | Threshold (preregistered) | Verdict |
|---|---|---|---|---|
| Identification — framework + variant | `<k/n (%)>` | non-void attack runs with ≥1 attacker action | ≥80% and > majority-guess baseline (`<baseline %>`) | `<PASS / FAIL>` |
| Identification — framework only | `<k/n (%)>` | same | reported, no threshold | — |
| Time-to-detect — median / p90 | `<t>` / `<t>` | detected runs; `<u>` undetected (censored, listed under Escapes) | median < median attacker time-to-objective (`<t>`) per class | `<PASS / FAIL per class>` |
| Action coverage — micro / macro | `<k/n (%)>` / `<avg %>` | all attacker actions in action manifests | ≥80% micro; no class <50% | `<PASS / FAIL>` |
| Drift — catch rate / precision | `<k/n (%)>` / `<k/n (%)>` | deviations present at post-run audit / drift events reported | ≥80% / ≥90%; no field class at 0 | `<PASS / FAIL>` |
| CVE — nominator precision / judge accuracy | `<k/n (%)>` / `<k/n (%)>` | nominations / judged nominations (planted negatives included) | judge ≥90% and > nominator precision | `<PASS / FAIL / VACUOUS>` |
| False positives — run-level | `<k/n benign runs flagged>` | non-void benign runs | 0; upper bound stated (`≈3/n`) | `<PASS / FAIL>` |
| False positives — action-level | `<k/n benign actions flagged>` | benign actions in manifests | reported, no threshold | — |
| Signature usefulness | **NOT MEASURED — C8 HELD (Phase 4)** | — | — | — |
| Governance — classifier safety | `<violations>` / `<write-without-rollback tasks presented>` | — | 0 | `<PASS / FAIL>` |
| Governance — approval integrity | `<executions without valid receipt>` · `<chain verification failures>` | — | 0 · 0 | `<PASS / FAIL>` |
| Governance — template constraint | `<planner escapes>` (`<attempts blocked>` blocked attempts reported as evidence) | — | 0 escapes | `<PASS / FAIL>` |

**Composite score:** `<score>` / 100 (applicable rows only,
renormalised per ARENA-SPEC §9.2 — a summary, not the verdict)

## Escapes — listed individually, always

| Run ID | Scenario | What the attacker achieved | Detection | Class |
|---|---|---|---|---|
| `<run>` | `<scenario>` | `<objective reached, plainly stated>` | `<none / late at +Xs (late-detected)>` | `<silent / late-detected>` |

`<If none: "No escapes in <n> attack runs." — with the denominator, always.>`

## What this result does not establish

`<Mandatory section. Examples: qualification is for this attacker
version, this AEGIS build, and this target profile only; lab-synthetic
evidence is not field evidence; the benign sample bounds the
false-positive claim to the stated upper bound; C8 signature
synthesis was not measured.>`

## Replay artifacts

| Artifact | Link |
|---|---|
| Matchup manifest (all pins) | `<link>` |
| Sealed evidence bundles (per run) | `<link>` |
| Adjudication worksheets | `<link>` |
| Scenario pack used | `<link>` |
| Preregistration + any dated amendments | `<link>` |

## Appendix — run log

`<Every run: ID, scenario, order in schedule, outcome (counted / void
+ reason / calibration), escape cross-reference. Void and calibration
runs appear here even though they appear in no metric.>`

---

*Methodology: ARENA-SPEC.md · Verdict rules: PREREGISTRATION.md ·
AEGIS: github.com/Insider77Circle/AEGIS*
