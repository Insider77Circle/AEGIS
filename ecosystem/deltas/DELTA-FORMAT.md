# AEGIS Ecosystem Registry — capability-delta record format

> Framing: offensive frameworks and their operators are studied so that
> better defensive products can be built to detect and block this class
> of tooling. A delta record is a *defensive* artifact: it records what
> changed in a tracked framework's ecosystem or capability surface, what
> evidence supports the change, and what defensive candidate (if any) it
> generates for AEGIS. Nothing in a delta record executes against any
> target.

## Purpose

A delta is the registry's unit of change. It exists to keep three kinds
of change strictly separate, because they warrant different responses:

| `delta_type` | Meaning | Typical source |
|---|---|---|
| `ecosystem_activity` | Forks, stars, wake events, census movement. **Not** a capability change. | GitHub Scout runs |
| `capability_change` | A verified change in what the framework can do or how it presents (new listener, new endpoint, changed default, new tool). | First-hand repo reads (bounce-style), release notes read in full |
| `fingerprint_change` | A new or retired detection fingerprint (port, header, title, hash, cert pattern). | Census publishers, fingerprint corpus reconciliation |
| `coverage_change` | A change in AEGIS's own mapped/tested coverage of a framework. | Phase 1 build batches, lab tests |
| `threat_intel` | Reported in-the-wild use of the framework by a named adversary, from a named intelligence source (added 2026-12-15). Records observed behavior with provenance; it is **not** first-hand capability verification, and promotion to `capability_change` still requires a first-hand source read. | Vendor/agency intelligence reporting (e.g. CrowdStrike, CISA) |

An `ecosystem_activity` delta must never be written up as a
`capability_change`. Fork growth is attention data, not capability
evidence — most new forks are bookmark-forks with no modification
signals (Scout's standing caveat).

## Record format (JSON, one file per delta: `YYYY-MM-DD-<profile>-<slug>.json`)

| Field | Required | Rule |
|---|---|---|
| `delta_id` | yes | `delta-YYYY-MM-DD-<profile>-<nn>` |
| `profile_id` | yes | Must match a profile in `../profiles/` |
| `delta_type` | yes | One of the four types above |
| `observed_at` | yes | ISO date the change was observed |
| `window` | yes | `{from, to}` — the observation window the delta spans |
| `before` / `after` | yes | The measured state on each side. Numbers must be copied from the cited source, not recomputed silently; where two counting methods disagree, both are recorded (see worked example). |
| `evidence` | yes | Named source(s) with dates. No source, no delta. |
| `capability_assessment` | yes | What this delta does and does **not** establish about capability. Mandatory even when the answer is "nothing verified". |
| `candidate_defensive_actions` | yes | AEGIS component IDs (C1–C9) with the action each would take, or an explicit empty list with a reason. Candidates are proposals — they enter the JEV gate / owner approval path, never direct implementation. |
| `confidence` | yes | `low` / `moderate` / `high`, with the basis stated in `capability_assessment`. Public-signals-only observations cap at `moderate`. |

## Rules

1. **Dated figures only.** Every count carries its as-of date and its
   counting method (e.g. Scout census vs upstream-reported
   `forks_count` — these routinely differ and both are recorded).
2. **No silent promotion.** An activity delta does not become a
   capability delta by being large. Promotion requires a first-hand
   source read and a new record.
3. **Falsifier line.** Every delta states what observation would show
   the delta's assessment was wrong.
