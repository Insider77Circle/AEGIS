"""The HITL approval queue — the only path from proposal to execution.

ARTEX's default is bypass-permissions execution. AEGIS inverts it:
nothing that writes state executes without an approval receipt issued
here, by a human, per item. The queue records who approved what, when,
and against which evidence — the receipt id is written back onto the
Proposal (guard.workers.remediate) and into the asset graph.

SCAFFOLD — queue semantics only; storage and UI are Phase 3 work.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Decision(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    ACCEPTED_RISK = "accepted_risk"   # drift stays; recorded, not remediated


@dataclass
class ApprovalReceipt:
    receipt_id: str
    proposal_ref: str        # proposal identity in the remediation store
    decision: Decision
    decided_by: str          # human identity — never the planner, never a worker
    decided_at: str          # ISO 8601 UTC
    note: str = ""


class ApprovalQueue:
    """In-memory reference semantics for the queue contract."""

    def __init__(self) -> None:
        self._pending: dict[str, object] = {}
        self._receipts: dict[str, ApprovalReceipt] = {}

    def submit(self, proposal_ref: str, proposal: object) -> None:
        self._pending[proposal_ref] = proposal

    def decide(self, receipt: ApprovalReceipt) -> None:
        # A receipt may only be recorded for a pending proposal, and only
        # a human caller path may construct one — enforced by the caller
        # contract in Phase 3, stated here so it is never ambiguous.
        if receipt.proposal_ref not in self._pending:
            raise KeyError(f"no pending proposal {receipt.proposal_ref!r}")
        self._receipts[receipt.proposal_ref] = receipt
        del self._pending[receipt.proposal_ref]

    def receipt_for(self, proposal_ref: str) -> ApprovalReceipt | None:
        return self._receipts.get(proposal_ref)
