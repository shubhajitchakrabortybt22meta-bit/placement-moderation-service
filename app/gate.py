from __future__ import annotations
from typing import List
from app.schema import FieldChange, DecisionLabel, RouteAction
from app.config import get_settings


def decide_route(label: DecisionLabel, confidence: float,
                 changes: List[FieldChange], fetch_ok: bool = True):
    """Return (action, reason, review_recommended)."""
    s = get_settings()

    if not fetch_ok:
        return RouteAction.FORWARD, "Could not fetch stored placement; forwarding for safety.", True

    if label == DecisionLabel.UNCERTAIN:
        if s.UNCERTAIN_ACTION == "forward":
            return RouteAction.FORWARD, "Uncertain; forwarding for safety.", True
        return RouteAction.SUPPRESS, "Uncertain; configured to suppress.", True

    if label == DecisionLabel.NO_CHANGE:
        return RouteAction.SUPPRESS, "No change in placement.", False

    # CHANGED or NEW
    big = any((c.pct_change() or 0) > s.MAX_PKG_JUMP_PCT for c in changes)
    if big:
        return RouteAction.FORWARD, f"{label.value} with large jump (> {int(s.MAX_PKG_JUMP_PCT*100)}%); flagged.", True
    if confidence < s.AUTO_CONFIDENCE_THRESHOLD:
        return RouteAction.FORWARD, f"{label.value} below auto-confidence; flagged.", True
    return RouteAction.FORWARD, f"{label.value} detected.", False
