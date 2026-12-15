# AEGIS — VARIATOR Defensive Tool Chains (Phase 1)

*Generated 2026-12-15, VARIATOR PAIRS mode with one RECOMBINE, chained
into the Phase 1 build pack. Analysis and recommendation ONLY: nothing
here was executed, no tool was run, no target was touched. Every chain
is a design proposal for the owner's own lab assets under the Human-Run
doctrine.*

Grounding rule (VARIATOR's own): a tool's IO is what its documentation
says, taken from the working tool-IO graph cache built from
kali.org/tools pages consulted 2026-12-14. Joins are labeled
**documented** (both tools' pages support the IO hand-off) or
**inferred** (artifact types match; no source documents the hand-off).
AEGIS's doctrine filters the catalog before novelty is considered: the
verify toolkit has no write primitives, no credential presentation, no
exploit-shaped sub-modes. Tools failing that filter are listed under
Exclusions with reasons — an excluded tool is a result, not an omission.

Context that changes the usual calculus: AEGIS verifies **its owner's
own assets**. Chains marked "active" below send requests to the
defended estate itself — that is the verify worker's job description —
and are not comparable to running the same tools against third parties.

---

## V1 — Certificate-driven shadow-subdomain drift (RECOMBINE)

**The unusual join, and the one Darell's "unusual combos" preference
points at.** Three documented parts that standard workflows keep apart:

1. **httpx-toolkit `-tls-probe` / `-extract-fqdn`** (documented output:
   TLS data plus FQDNs extracted from certificates) — a TLS observation
   on known assets yields *names nobody enumerated*: SANs and cert-only
   hostnames.
2. **dnsx** (documented: per-name DNS records as JSONL; `-rtf` filter =
   names with no records of a given type) — each extracted name is
   resolved; the sieve separates live names from dangling ones.
3. The survivors feed **baselines/observations** as candidate assets;
   the dangling ones feed drift review.

**Mechanism:** certificates are issued ahead of, and outlive, DNS.
Cert-extracted names that resolve are shadow assets missing from the
asset graph; cert-extracted names whose CNAME target is dead are
dangling records on the owner's own estate — the exact class the DOL
VDP work kept finding on someone else's. Turned inward, it is a
self-audit.

**Why not the standard route:** subdomain enumeration (subfinder/amass
class) finds names from passive sources; this chain finds names from
*the estate's own certificates*, including names no passive source
carries, and immediately grades them by resolvability.

**Falsifier:** if, on the lab estate, cert extraction yields no names
beyond what passive enumeration already produced across a full
certificate rotation, the chain adds nothing and collapses to ordinary
enumeration.

**Status of the join:** each tool's IO is documented; the three-way
composition is **inferred** (no source documents this hand-off).

## V2 — TLS configuration verification (tls_config check)

**sslyze `--certinfo` + protocol/cipher enumeration → JSON → baseline
comparator** on `approved_cert_fingerprints`. Documented IO (sslyze
consumes a host:port target list, produces TLS analysis JSON including
certificate info).

**Ceiling, stated plainly:** sslyze's vulnerability sub-checks
(heartbleed, ROBOT, CCS injection, CRIME) are exploit-shaped probes.
They are **excluded** from the verify toolkit — AEGIS's `cve_condition`
check establishes a CVE's *condition* (affected version/config
reported), never that the flaw fires. The chain uses certinfo and
negotiation data only. This restriction is the difference between the
toolkit's founding invariant and a scanner with a defensive label.

**Alternative source for the same observation:** httpx-toolkit
`-tls-grab` (documented: TLS data and JARM per host) where a lighter
touch suffices; JARM drift is itself a serviceable config-digest
signal. Falsifier for the sslyze choice: if certinfo+negotiation JSON
cannot be produced without also triggering the vulnerability
sub-checks in the packaged version, sslyze leaves the toolkit and
httpx `-tls-grab` becomes the sole TLS source.

## V3 — Port drift via ndiff (exposed_ports check + C4 differ)

**nmap `-oX` scan at T₀ and T₁ → ndiff (documented: consumes exactly
two Nmap XML files, produces their diff) → parsed into `drift_events`**
against `expected_open_ports`.

The novelty is narrow and stated narrowly: ndiff is a reporting aid in
standard practice; here it is the *comparator engine* for the port
field of the drift differ (build-pack C4), its text/XML diff
normalized into the differ's set-delta shape. Documented join
throughout. Falsifier: ndiff output shapes that the normalizer cannot
parse deterministically (host-level restructuring between scans is the
known risk) — if parse failures exceed a small fraction of lab scans,
C4 grows its own XML comparator and ndiff leaves the chain.

## V4 — DNS posture and the dangling sieve (asset-graph hygiene)

**dnsx JSONL per-name records → observations** for every graph asset,
with the `-rtf` pattern (has CNAME, no A) run as a standing sieve over
the estate. Documented IO. This is the DOL deep-pass join (J-class
sieve) re-pointed at the owner's own names: a dangling CNAME on a
defended asset is a drift event with takeover-shaped consequences, and
it is detectable with resolver queries only — dnsx queries resolvers,
not target hosts, so this leg is the lowest-traffic check in the set.
Falsifier: none structural; the risk is noise — wildcard DNS answers
can mask dangling targets, and dnsx's documented wildcard
detection/filtering is the stated mitigation, to be validated on the
lab estate.

## V5 — Auth-boundary and version evidence (auth_boundary + cve_condition)

- **httpx-toolkit** per-endpoint status codes (documented output)
  → the auth_boundary observation: protected endpoints' unauthenticated
  response classification (refuse/redirect vs serve). No credentials
  are presented at any point — the check is defined by that absence.
- **whatweb at aggression 1** (documented: one HTTP request per target
  plus redirects at that level; 900+ fingerprint plugins returning
  technology and *version* evidence) → the nominator-grade version
  evidence the `cve_condition` check judges against a CVE's conditions.

Both are active probers by their own documentation; both are pointed
only at the defended estate. Falsifier for whatweb's place: if
aggression-1 fingerprints prove too coarse to separate affected from
unaffected versions on the lab corpus, cve_condition falls back to
banner/config evidence only and its coverage statement shrinks —
recorded as a coverage loss, not papered over with a louder scan.

## V6 — Proxy capture → CapturedPair digests (Phase 4 feeder, design only)

Two documented capture mechanics, one inferred hand-off:

- **mitmproxy reverse-proxy mode** (documented: `reverse:SPEC` mode;
  `--save-stream-file`/`-w` saves flow files) placed in front of an
  internal API or honeypot → saved flows → normalized into the
  scaffold's `CapturedPair` digests.
- **tshark** at a honeypot capture point (documented: consumes live
  interfaces or pcap, produces field-extracted rows via `-T fields`)
  → request-shape rows where TLS interception is not in play. tshark
  sends nothing; it observes at the operator's own capture point.

The hand-off (flows/rows → digest clustering for C8 signature
candidates) is **inferred** and is Phase 4 work regardless — C8 is HELD
at the gate (see BUILD-PACK.md) until a real capture corpus exists.
This chain is recorded now so Phase 4 starts from a designed intake,
not a blank page.

## Exclusions — tools considered and kept out of the verify toolkit

| Tool | Why excluded |
|---|---|
| **nuclei** | Template scanner whose documented classes include fuzzing/DAST and crafted requests across protocols. Its findings are exploitation-adjacent by design; AEGIS condition checks are version/config presence only. |
| **hydra** (and the credential chain around it) | Presents credentials. The auth_boundary check is defined by presenting none. |
| **katana** | Crawler with automatic form filling and high default request volume — interaction, not observation. |
| **zaproxy (scanner modes)** | Scanner-class vulnerability testing; excluded on the same ground as nuclei. (Its passive proxy history is not needed — mitmproxy covers the capture role with documented flow files.) |
| **subjack** | Takeover-oriented checker. The defensive content of its idea (find dangling names) is fully covered by dnsx `-rtf` in V4 without a claimability probe. |
| **wafw00f** | Its inconclusive path sends deliberately WAF-provoking requests. AEGIS does not provoke its own edge to identify it; WAF identity belongs in the reviewed inventory, not in a probe result. |

## Chain-to-batch map

| Chain | Serves | Build batch |
|---|---|---|
| V1 | asset-graph completeness, drift intake | B5 (with V2–V5) |
| V2 | `tls_config` check | B5 |
| V3 | `exposed_ports` check, C4 port comparator | B4/B5 |
| V4 | DNS observations, dangling sieve | B5 |
| V5 | `auth_boundary`, `cve_condition` checks | B5 |
| V6 | proxy intake design (C8 feeder) | Phase 4 |
