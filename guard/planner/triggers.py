"""AEGIS planner intake — trigger-driven wakeups.

ARTEX's planner runs open-ended until a target's attack surface is
exhausted. AEGIS inverts that: the planner sleeps until an event opens an
engagement. Every event is normalized to a DefensiveEvent before the
planner sees it; adapters never hand the planner raw vendor payloads.

Event sources (adapters to implement in Phase 1):
  - siem_webhook   : SIEM/EDR alert webhooks
  - deploy_event   : new host / service / subdomain deployment events
  - cve_feed       : CVE items matched against the asset graph
  - drift_event    : baseline drift detected by the state differ
  - proxy_capture  : probing cluster synthesized by the recording proxy

SCAFFOLD — interfaces and invariants only. No live adapters yet.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class EventKind(str, Enum):
    SIEM_ALERT = "siem_alert"
    DEPLOY = "deploy"
    CVE = "cve"
    DRIFT = "drift"
    PROXY_CAPTURE = "proxy_capture"


@dataclass(frozen=True)
class DefensiveEvent:
    """One normalized defensive event = one potential engagement."""

    kind: EventKind
    asset_id: str                 # asset-graph id the event concerns
    summary: str                  # human-readable, one line
    evidence_ref: str             # pointer to the raw record (never inlined PII)
    severity_hint: str = "unknown"  # source's claim — a hint, not a verdict
    raw: dict = field(default_factory=dict, repr=False)

    def objective(self) -> str:
        """The defensive objective this event opens with."""
        return {
            EventKind.SIEM_ALERT: "verify_exposure",
            EventKind.DEPLOY: "verify_exposure",
            EventKind.CVE: "validate_patch_state",
            EventKind.DRIFT: "generate_remediation",
            EventKind.PROXY_CAPTURE: "synthesize_signature",
        }[self.kind]


class EventSource:
    """Adapter interface. Implementations poll or receive one source and
    yield DefensiveEvents. An adapter must never execute anything."""

    name: str = "unnamed"

    def poll(self) -> list[DefensiveEvent]:
        raise NotImplementedError
