"""Remediation executors — proposal producers, never executors.

A remediation worker's output is a Proposal: the exact change (Ansible
playbook, Terraform plan, firewall/WAF rule, IAM policy diff, hardening
script), its expected effect, and its rollback. The worker holds no
credentials for any target and has no execution path. Execution happens
only through guard.approvals after a human approval receipt exists, and
the receipt is recorded against the proposal.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Proposal:
    asset_id: str
    title: str
    action_class: str            # guard.planner.budget.ActionClass value
    change_format: str           # ansible | terraform | waf_rule | iam_diff | script
    change_body: str             # the exact diff / playbook / plan text
    expected_effect: str
    rollback_body: str           # the inverse change; empty = not reversible
    evidence_refs: list[str] = field(default_factory=list)  # drift/CVE/proxy evidence
    approval_receipt: str | None = None   # set by guard.approvals only

    @property
    def reversible(self) -> bool:
        return bool(self.rollback_body)

    @property
    def executable(self) -> bool:
        """A proposal is executable only with an approval receipt.
        This property is the whole doctrine in one line."""
        return self.approval_receipt is not None
