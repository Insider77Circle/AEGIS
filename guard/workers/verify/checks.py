"""Verification workers — read-only by construction.

The verify toolkit has NO write primitives: no payload delivery, no
authentication attempts with real credentials, no state mutation of any
kind. A check observes and reports. If a check would need to write,
exploit, or authenticate to answer its question, it is not a verify
check — it does not belong in this toolkit.

Each check is declarative: what it observes, what evidence it returns,
and which baseline field its observation feeds (guard/state).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CheckSpec:
    name: str
    observes: str          # what is read, in plain terms
    evidence: str          # what the worker returns
    baseline_field: str    # asset-graph baseline field this feeds


CHECKS: tuple[CheckSpec, ...] = (
    CheckSpec(
        "tls_config",
        "TLS versions, cipher suites, certificate chain and fingerprint "
        "presented by the service",
        "negotiated parameters + presented cert fingerprint",
        "approved_cert_fingerprints",
    ),
    CheckSpec(
        "exposed_ports",
        "which TCP/UDP ports answer on the asset",
        "open-port set with banners where passively offered",
        "expected_open_ports",
    ),
    CheckSpec(
        "auth_boundary",
        "whether protected endpoints refuse unauthenticated requests "
        "(status/redirect behaviour only — no credentials are presented)",
        "per-endpoint unauthenticated response classification",
        "auth_boundary_state",
    ),
    CheckSpec(
        "cve_condition",
        "whether the *condition* for a CVE is present: affected version "
        "or configuration reported by the service — never exploitation",
        "version/config evidence matched against the CVE's conditions",
        "patch_state",
    ),
    CheckSpec(
        "config_digest",
        "digest of served configuration artefacts the asset publishes "
        "(security headers, well-known files, service banners)",
        "digest + the artefact set hashed",
        "approved_config_digests",
    ),
)
