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

## Diagrams

### The inversion — one architecture, two directions

```mermaid
flowchart LR
    subgraph OFF ["❌ ARTEX — offensive loop"]
        direction TB
        O1([Target selected]) --> O2([Planner:<br/>exhaust the attack surface])
        O2 --> O3([Workers:<br/>exploit execution])
        O3 --> O4([Asset graph:<br/>hosts, endpoints, vulns])
        O4 --> O5([Proxy:<br/>record outbound traffic])
        O5 --> O2
    end
    subgraph DEF ["✅ AEGIS — defensive loop"]
        direction TB
        D1([Event arrives:<br/>SIEM · deploy · CVE · drift]) --> D2([Planner:<br/>defensive objective])
        D2 --> D3([Budget gate:<br/>blast-radius check])
        D3 --> D4([Verify workers:<br/>read-only checks])
        D4 --> D5([Asset graph:<br/>baseline vs live state])
        D5 --> D6{Drift?}
        D6 -- no --> D1
        D6 -- yes --> D7([Remediation proposal])
        D7 --> D8([Human approval queue])
        D8 --> D9([Execute + record receipt])
        D9 --> D1
    end
    style OFF fill:#2d0000,stroke:#ff4444,color:#fff
    style DEF fill:#001a12,stroke:#2dd4bf,color:#fff
    style O1 fill:#3d0000,stroke:#ff6666,color:#fff
    style O2 fill:#3d0000,stroke:#ff6666,color:#fff
    style O3 fill:#3d0000,stroke:#ff6666,color:#fff
    style O4 fill:#3d0000,stroke:#ff6666,color:#fff
    style O5 fill:#3d0000,stroke:#ff6666,color:#fff
    style D1 fill:#003324,stroke:#2dd4bf,color:#fff
    style D2 fill:#003324,stroke:#2dd4bf,color:#fff
    style D3 fill:#134e4a,stroke:#facc15,color:#fff
    style D4 fill:#003324,stroke:#2dd4bf,color:#fff
    style D5 fill:#003324,stroke:#2dd4bf,color:#fff
    style D6 fill:#134e4a,stroke:#facc15,color:#fff
    style D7 fill:#1e3a5f,stroke:#60a5fa,color:#fff
    style D8 fill:#4a044e,stroke:#e879f9,color:#fff
    style D9 fill:#003324,stroke:#2dd4bf,color:#fff
```

### Anatomy — where each inverted subsystem sits

```mermaid
flowchart TB
    subgraph INTAKE ["📡 Event intake — guard/planner/triggers.py"]
        E1[SIEM / EDR webhooks]
        E2[Deployment events]
        E3[CVE feed matcher]
        E4[Drift events]
        E5[Proxy capture clusters]
    end
    P([🧭 Defensive planner<br/>verify · validate · remediate])
    B{🛡️ Blast-radius budget<br/>guard/planner/budget.py}
    subgraph WORKERS ["🔧 Workers"]
        V[Verify workers<br/>read-only · no write primitives]
        R[Remediation workers<br/>produce proposals, never execute]
    end
    subgraph STATE ["🗄️ Asset graph + baselines — guard/state"]
        G[(SQLite: assets · baselines<br/>observations · drift_events)]
    end
    A([👤 Human approval queue<br/>guard/approvals])
    X([⚙️ Approved execution<br/>receipt recorded])
    subgraph PROXY ["🪤 Recording proxy — guard/proxy"]
        H[Honeypot / internal API front]
        S[Signature synthesis<br/>WAF · rate-limit · detection]
    end
    INTAKE --> P
    P --> B
    B -- READ_ONLY --> V
    B -- REVERSIBLE / DISRUPTIVE --> R
    V --> G
    G -- drift --> E4
    R --> A
    A -- approved --> X
    A -- rejected / accepted-risk --> G
    X --> G
    H --> S
    S --> E5
    style INTAKE fill:#0f172a,stroke:#38bdf8,color:#fff
    style WORKERS fill:#0f172a,stroke:#a78bfa,color:#fff
    style STATE fill:#0f172a,stroke:#2dd4bf,color:#fff
    style PROXY fill:#0f172a,stroke:#fb923c,color:#fff
    style P fill:#003324,stroke:#2dd4bf,color:#fff
    style B fill:#451a03,stroke:#facc15,color:#fff
    style V fill:#1e1b4b,stroke:#a78bfa,color:#fff
    style R fill:#1e1b4b,stroke:#a78bfa,color:#fff
    style G fill:#022c22,stroke:#2dd4bf,color:#fff
    style A fill:#4a044e,stroke:#e879f9,color:#fff
    style X fill:#003324,stroke:#4ade80,color:#fff
    style H fill:#431407,stroke:#fb923c,color:#fff
    style S fill:#431407,stroke:#fb923c,color:#fff
```

### The gate every change passes

```mermaid
flowchart LR
    T([Proposed task]) --> C{Classify}
    C -- no writes --> RO[🟢 READ_ONLY<br/>schedule freely]
    C -- writes, has inverse --> RV[🟡 REVERSIBLE<br/>proposal → approval queue]
    C -- writes, no inverse<br/>or core service --> DS[🔴 DISRUPTIVE<br/>escalation before proposal]
    C -- cannot classify --> DS
    RV --> Q{👤 Human decision}
    Q -- approve --> EX([Execute<br/>receipt recorded])
    Q -- reject --> AR([Archived<br/>with reason])
    Q -- accept risk --> AK([Drift marked<br/>accepted_risk])
    style RO fill:#052e16,stroke:#4ade80,color:#fff
    style RV fill:#422006,stroke:#facc15,color:#fff
    style DS fill:#450a0a,stroke:#f87171,color:#fff
    style Q fill:#4a044e,stroke:#e879f9,color:#fff
    style EX fill:#052e16,stroke:#4ade80,color:#fff
    style AR fill:#1c1917,stroke:#a8a29e,color:#fff
    style AK fill:#1c1917,stroke:#a8a29e,color:#fff
```

### Head to head — AEGIS vs. an offensive attack agent

AEGIS never strikes back. It wins the way a guard wins: by seeing the
probe, closing the opening, and making the next attempt cost more than
the last — while the attacker's own traffic becomes the evidence that
hardens the surface. The race is cycle time: their recon → exploit loop
against AEGIS's detect → verify → propose → approve → harden loop.

```mermaid
flowchart TB
    subgraph ATK ["🔴 Offensive agent"]
        direction TB
        A1([Recon: scan ports,<br/>enumerate endpoints]) --> A2([Probe: test auth boundary,<br/>try CVE conditions])
        A2 --> A3([Adapt: new payloads,<br/>new paths])
        A3 --> A2
    end
    subgraph EDGE ["🛡️ The guarded surface"]
        direction TB
        S1[Internal APIs / honeypot segment<br/>behind the recording proxy]
    end
    subgraph DEF ["🟢 AEGIS"]
        direction TB
        D1([Proxy captures the probing<br/>request/response pairs]) --> D2([Verify workers confirm<br/>what is actually exposed])
        D2 --> D3{Real exposure<br/>or drift?}
        D3 -- exposure --> D4([Synthesize signature +<br/>remediation proposal])
        D3 -- noise --> D5([Log & baseline<br/>stays silent])
        D4 --> D6([👤 Approval queue])
        D6 -- approved --> D7([WAF rule pushed · port closed ·<br/>config hardened — receipt recorded])
        D7 --> D8([Attacker's next probe<br/>meets a smaller surface])
    end
    A1 --> S1
    A2 --> S1
    S1 --> D1
    D8 --> S1
    A3 -. "their traffic becomes<br/>our training evidence" .-> D1
    style ATK fill:#2d0000,stroke:#ff4444,color:#fff
    style EDGE fill:#111827,stroke:#9ca3af,color:#fff
    style DEF fill:#001a12,stroke:#2dd4bf,color:#fff
    style A1 fill:#3d0000,stroke:#ff6666,color:#fff
    style A2 fill:#3d0000,stroke:#ff6666,color:#fff
    style A3 fill:#3d0000,stroke:#ff6666,color:#fff
    style S1 fill:#1f2937,stroke:#9ca3af,color:#fff
    style D1 fill:#431407,stroke:#fb923c,color:#fff
    style D2 fill:#003324,stroke:#2dd4bf,color:#fff
    style D3 fill:#134e4a,stroke:#facc15,color:#fff
    style D4 fill:#1e3a5f,stroke:#60a5fa,color:#fff
    style D5 fill:#1c1917,stroke:#a8a29e,color:#fff
    style D6 fill:#4a044e,stroke:#e879f9,color:#fff
    style D7 fill:#052e16,stroke:#4ade80,color:#fff
    style D8 fill:#003324,stroke:#2dd4bf,color:#fff
```

The honest constraints, stated rather than hidden: the approval gate is
a deliberate brake — a fully autonomous attacker cycles faster than a
human approves, which is why Tier 2 (bounded auto-execution) exists for
lab scopes and why signature proposals arrive with their evidence
pre-attached, so approval is a review, not an investigation. And the
engagement stops at the boundary: AEGIS studies the attacker's
*behaviour on our surface* — it does not pursue, probe back, or touch
operator infrastructure.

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
