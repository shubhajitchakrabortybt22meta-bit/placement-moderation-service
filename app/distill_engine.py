from __future__ import annotations
from typing import Optional
from app.distill_schema import DistillPlacementEvent
from app.distill_normalizer import normalize_distill_placement
from app.comparator import compare
from app.adjudicator import adjudicate
from app.gate import decide_route
from app.schema import PlacementData, ModerationResult, DecisionLabel, RouteAction


def moderate_distill_placement(ev: DistillPlacementEvent,
                               known: Optional[PlacementData],
                               fetch_ok: bool = True) -> ModerationResult:
    # not a placement doc -> nothing to do
    if not ev.is_placement_event():
        return ModerationResult(event_id=ev.event_id, college_id=ev.college_id,
            label=DecisionLabel.UNCERTAIN, action=RouteAction.SUPPRESS, confidence=1.0,
            reason="No PLACEMENT data in document.", review_recommended=False)

    log_note = f" (also present: {', '.join(ev.other_tags_present)})" if ev.other_tags_present else ""

    try:
        incoming, is_interim = normalize_distill_placement(ev.placement_text, ev.college_id)
    except Exception as e:
        return ModerationResult(event_id=ev.event_id, college_id=ev.college_id,
            label=DecisionLabel.UNCERTAIN, action=RouteAction.FORWARD, confidence=0.0,
            reason=f"Normalizer failed: {type(e).__name__}{log_note}", review_recommended=True)

    # interim / unreported (0 / blank) -> forward + flag, never compare a null to zero
    if is_interim or (incoming.highest_package_inr is None and incoming.average_package_inr is None):
        return ModerationResult(event_id=ev.event_id, college_id=ev.college_id,
            label=DecisionLabel.UNCERTAIN, action=RouteAction.FORWARD, confidence=0.5,
            reason=f"Interim/unreported placement (0 or blank); forwarding for review{log_note}",
            review_recommended=True)

    # normal path: compare -> adjudicate -> route
    changes = compare(incoming, known) if known else []
    label, conf, why = adjudicate(incoming, known, changes)
    action, route_reason, review = decide_route(label, conf, changes, fetch_ok)
    return ModerationResult(event_id=ev.event_id, college_id=ev.college_id,
        label=label, action=action, confidence=conf,
        reason=f"{why} | {route_reason}{log_note}", review_recommended=review,
        changes=changes if action == RouteAction.FORWARD else [])
