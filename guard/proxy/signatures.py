"""Recording proxy, repurposed: telemetry & signature synthesis.

ARTEX's proxy records outbound exploit traffic as evidence. AEGIS places
the proxy in front of critical internal APIs and honeypot segments and
records INBOUND probing. Captured request/response pairs are clustered
into CANDIDATE behavioral signatures — WAF rules, rate-limit policies,
detection patterns.

A candidate is a proposal object (guard.workers.remediate.Proposal with
change_format 'waf_rule' or a detection-pattern body): it enters the
approval queue with its evidence attached. Nothing synthesized here is
pushed to any edge defense by this module.

SCAFFOLD — clustering and rule synthesis are Phase 4 work.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CapturedPair:
    """One proxied request/response, as recorded."""

    ts: str                 # ISO 8601 UTC
    src: str                # source identifier as recorded by the proxy
    method: str
    path: str
    status: int
    request_digest: str     # sha256 of the normalized request shape
    response_digest: str    # sha256 of the normalized response shape


@dataclass
class SignatureCandidate:
    pattern_summary: str                  # what behaviour this captures
    rule_format: str                      # waf_rule | rate_limit | detection_pattern
    rule_body: str                        # the candidate rule text
    evidence: list[CapturedPair] = field(default_factory=list)

    @property
    def evidence_count(self) -> int:
        return len(self.evidence)
