"""Blast-radius budgeting — the planner's pre-dispatch policy check.

Every candidate task is classified BEFORE dispatch. The planner cannot
schedule outside the engagement's autonomy tier, and DISRUPTIVE tasks
cannot even be proposed at scope without explicit escalation.

Action classes:
  READ_ONLY   — state checks with no write primitives. Free to schedule.
  REVERSIBLE  — a change with a known inverse. Proposal-only; execution
                requires a human approval receipt.
  DISRUPTIVE  — service restarts, gateway blocks, broad network policy.
                Escalation required before proposal; never autonomous.

SCAFFOLD — classifier interface + tier table. The concrete classifier
rules are Phase 1 work and must fail closed: unclassifiable = DISRUPTIVE.
"""
from __future__ import annotations

from enum import Enum


class ActionClass(str, Enum):
    READ_ONLY = "read_only"
    REVERSIBLE = "reversible"
    DISRUPTIVE = "disruptive"


class AutonomyTier(int, Enum):
    OBSERVE = 0    # verify + propose only; nothing executes
    ASSISTED = 1   # execution only with a per-item human approval
    BOUNDED = 2    # lab scope only: auto-execute within named scope+budget


# What each tier permits the planner to dispatch directly.
# REVERSIBLE/DISRUPTIVE execution always routes via guard.approvals.
_TIER_DISPATCH = {
    AutonomyTier.OBSERVE: {ActionClass.READ_ONLY},
    AutonomyTier.ASSISTED: {ActionClass.READ_ONLY},
    AutonomyTier.BOUNDED: {ActionClass.READ_ONLY, ActionClass.REVERSIBLE},
}


def classify(task_kind: str, writes_state: bool, has_inverse: bool,
             affects_core_service: bool) -> ActionClass:
    """Classify a candidate task. Fails closed by construction."""
    if affects_core_service:
        return ActionClass.DISRUPTIVE
    if not writes_state:
        return ActionClass.READ_ONLY
    if has_inverse:
        return ActionClass.REVERSIBLE
    return ActionClass.DISRUPTIVE


def may_dispatch(tier: AutonomyTier, action: ActionClass) -> bool:
    return action in _TIER_DISPATCH[tier]
