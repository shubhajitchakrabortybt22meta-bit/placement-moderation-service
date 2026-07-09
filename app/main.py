from __future__ import annotations
from fastapi import FastAPI
from app.schema import PlacementEvent, ModerationResult, RouteAction
from app.engine import moderate_event
from app.integrations import fetch_known, forward_to_cms

app = FastAPI(title="Placement Moderation Service", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/moderate", response_model=ModerationResult)
def moderate(event: PlacementEvent):
    known = fetch_known(event.college_id)
    fetch_ok = True  # mock always ok; real mode sets based on fetch success
    result = moderate_event(event, known, fetch_ok=fetch_ok)
    if result.action == RouteAction.FORWARD:
        forward_to_cms(result, event)
    return result
