# AEGIS Ecosystem Registry

> Framing, per the repo's standing rule: offensive frameworks and their
> operators are studied so that better defensive products can be built
> to detect and block this class of tooling. AEGIS is that defensive
> product. This registry is defensive in function: it records what is
> publicly known about the autonomous offensive-framework ecosystem so
> AEGIS's verify, diff, and propose components know what shapes to watch
> for. Nothing here executes against any target.

## What this is

A machine-readable registry of the autonomous offensive-framework
ecosystem AEGIS defends against, built **only from verified local
sources** — GitHub Scout runs, the REVENANT fork census, and the
Module 1 fingerprint corpus. The registry's discipline:

- **Provenance on every factual block** (named source + as-of date).
- **UNSPECIFIED, never invented.** Any value no named source establishes
  is the literal string `UNSPECIFIED`. Blank is a validation failure.
- **Fingerprints are census-grade, not gospel.** Most derive from
  third-party censuses (Spectrum, RST Cloud, GitGuardian, ThreatDefence,
  AiStrike) reconciled by Module 1 on 2026-12-13; each record keeps its
  own source. Values verified first-hand from a framework's own repo are
  labelled as such (Module 1 bounce run, 2026-12-13).
- **Version-skew label (ARTEX).** BaaRai/ARTEX is a *continuation* of the
  deleted Autumn-27 upstream (2,717 commits, v0.7.x line), not a mirror.
  ARTEX fingerprints and surface data may describe the continuation or
  the Nov 2026 census population rather than any single deployment.
- **Observed in the wild (ARTEX).** The ARTEX profile now carries an
  `observed_campaigns` record: VAPOR PANDA's global ARTEX campaign as
  reported by CrowdStrike Intelligence (first reported Oct 2026; follow-up
  retrieved 2026-12-15) — ~290 organizations, almost 60 countries, with
  the defensive-signal set recorded alongside it. Reported use, not
  first-hand verification; see `deltas/2026-12-15-artex-vapor-panda-crowdstrike.json`.

## Coverage matrix

Fork censuses are dated because they move daily. Two counting methods
exist and disagree; the Scout census is used here, with the
upstream-reported `forks_count` noted in each profile.

| Framework | Upstream | Version tracked | Fork census (2026-12-15, Scout) | Profile completeness | AEGIS coverage status |
|---|---|---|---|---|---|
| ARTEX | BaaRai/ARTEX | v0.7.x continuation line + observed wild build strings | 15,418 | Substantial — identity, license, surface and 35 fingerprints verified; tool inventory UNSPECIFIED | MAPPED-DESIGN-ONLY (C3 exposed_ports / auth_boundary, C4, C8-held) |
| PentAGI | vxcontrol/pentagi | UNSPECIFIED (no release verified locally) | 6,286 | Substantial — compose listener set verified first-hand; planner/tool detail UNSPECIFIED | MAPPED-DESIGN-ONLY (C3 exposed_ports / tls_config, C4) |
| Strix | usestrix/strix | UNSPECIFIED | 9,817 | Moderate — viewer surface verified from code; most architecture UNSPECIFIED | MAPPED-DESIGN-ONLY (C3 auth_boundary / exposed_ports) |
| HexStrike AI | 0x4m4/hexstrike-ai | UNSPECIFIED | 3,284 | Moderate — port 8888 + bind behaviour verified; thin fingerprint set (1 record) | MAPPED-DESIGN-ONLY (C3 exposed_ports / auth_boundary, C2) |
| Cairn | UNSPECIFIED | UNSPECIFIED | UNSPECIFIED | **Watchlist stub** — fingerprints only | NONE |
| Cyber Strike AI | UNSPECIFIED | UNSPECIFIED | UNSPECIFIED | **Watchlist stub** — fingerprints only | NONE |

Four-framework fork total: **34,805** (Scout census, 2026-12-15). The
REVENANT FORK-CENSUS counted **34,321** on 2026-12-14 (ARTEX 14,991 /
Strix 9,789 / PentAGI 6,265 / HexStrike 3,276). Both figures are kept,
dated — the difference is one day of growth plus counting method.

**"MAPPED-DESIGN-ONLY" means exactly that:** the Phase 1 build pack's
components (C1–C9) have a documented design relation to each framework's
exposure shapes. No AEGIS check has been executed against any framework
instance, in a lab or anywhere else. A coverage status of TESTED requires
lab evidence that does not yet exist.

## Layout

- `profiles/` — one JSON profile per framework, validated against
  `schema/profile.schema.json`.
- `schema/profile.schema.json` — the profile contract: required blocks,
  provenance requirements, the UNSPECIFIED rule, ATT&CK mapping format.
- `deltas/` — the capability-delta record format (`DELTA-FORMAT.md`)
  plus worked examples. Deltas keep ecosystem activity, capability
  change, fingerprint change, and AEGIS coverage change in separate
  record types so activity is never laundered into capability evidence.

## How a profile grows

1. A Scout run or census moves → an `ecosystem_activity` delta.
2. A first-hand repo read (bounce-style, docs vs code) verifies a
   surface or capability fact → profile block updated, provenance
   replaced, `capability_change` delta filed.
3. A Phase 1 batch is built and lab-tested → coverage status moves from
   MAPPED-DESIGN-ONLY to TESTED-LAB via a `coverage_change` delta.
   Nothing skips step 2 or 3 on the strength of step 1.
