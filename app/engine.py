from __future__ import annotations
from typing import Optional, Dict
from app.schema import PlacementEvent, PlacementData, ModerationResult, DecisionLabel, RouteAction
from app.normalizer import normalize
from app.comparator import compare
from app.adjudicator import adjudicate
from app.gate import decide_route

_DEDUP: Dict[str, ModerationResult] = {}


def moderate_event(event: PlacementEvent, known: Optional[PlacementData], fetch_ok: bool = True) -> ModerationResult:
    if event.event_id in _DEDUP:
        return _DEDUP[event.event_id]

    try:
        incoming = normalize(event.raw_text, event.college_id)
    except Exception as e:
        res = ModerationResult(event_id=event.event_id, college_id=event.college_id,
                               label=DecisionLabel.UNCERTAIN, action=RouteAction.FORWARD,
                               confidence=0.0, reason=f"Normalizer failed: {type(e).__name__}",
                               review_recommended=True)
        _DEDUP[event.event_id] = res
        return res

    changes = compare(incoming, known) if known else []
    label, conf, why = adjudicate(incoming, known, changes)
    action, route_reason, review = decide_route(label, conf, changes, fetch_ok)

    res = ModerationResult(event_id=event.event_id, college_id=event.college_id,
                           label=label, action=action, confidence=conf,
                           reason=f"{why} | {route_reason}", review_recommended=review,
                           changes=changes if action == RouteAction.FORWARD else [])
    _DEDUP[event.event_id] = res
    return res


def reset_dedup():
    _DEDUP.clear()
