from __future__ import annotations
from typing import Optional, List
import json
import httpx
from app.config import get_settings
from app.schema import PlacementData, PlacementEvent, ModerationResult

_MOCK_CMS: List[dict] = []

# mock stored placement (until real CD API wired)
_MOCK_KNOWN = {
    "25881": PlacementData(college_id="25881", highest_package_inr=5000000,
                           average_package_inr=1200000, parse_confidence=1.0),
}


def fetch_known(college_id: str) -> Optional[PlacementData]:
    s = get_settings()
    if s.USE_MOCK_INTEGRATIONS:
        return _MOCK_KNOWN.get(college_id)
    # REAL MODE — fill once CD placement API contract confirmed
    if not s.CD_API_URL:
        return None
    payload = [{"entity_id": college_id, "data_type": "placement"}]
    headers = {"Api-Key": s.CD_API_KEY, "Content-Type": "application/x-www-form-urlencoded"}
    if s.CD_API_COOKIE:
        headers["Cookie"] = s.CD_API_COOKIE
    try:
        with httpx.Client(timeout=15.0) as c:
            r = c.post(s.CD_API_URL, headers=headers, data={"data": json.dumps(payload)})
            r.raise_for_status()
            body = r.json()
    except Exception:
        return None
    # TODO: map real response -> PlacementData (field names TBD from CD team)
    return None


def forward_to_cms(result: ModerationResult, event: PlacementEvent) -> bool:
    s = get_settings()
    payload = {
        "event_id": result.event_id, "college_id": result.college_id,
        "label": result.label.value, "review_recommended": result.review_recommended,
        "confidence": result.confidence, "reason": result.reason,
        "changes": [c.model_dump() for c in result.changes], "raw_text": event.raw_text,
    }
    if s.USE_MOCK_INTEGRATIONS:
        _MOCK_CMS.append(payload)
        return True
    if not s.CMS_FORWARD_URL:
        return False
    headers = {"Authorization": f"Bearer {s.CMS_API_KEY}"} if s.CMS_API_KEY else {}
    try:
        with httpx.Client(timeout=10.0) as c:
            c.post(s.CMS_FORWARD_URL, json=payload, headers=headers).raise_for_status()
        return True
    except Exception:
        return False


def mock_cms(): return _MOCK_CMS
def reset_cms(): _MOCK_CMS.clear()
