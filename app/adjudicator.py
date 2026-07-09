from __future__ import annotations
from typing import List, Optional
from app.schema import PlacementData, FieldChange, DecisionLabel


def adjudicate(incoming: PlacementData, known: Optional[PlacementData],
               changes: List[FieldChange]) -> tuple[DecisionLabel, float, str]:
    """Return (label, confidence, reason)."""
    # no stored record on file
    if known is None or (known.highest_package_inr is None and known.average_package_inr is None):
        if incoming.highest_package_inr is None and incoming.average_package_inr is None:
            return DecisionLabel.UNCERTAIN, 0.3, "No placement data on either side."
        return DecisionLabel.NEW, 0.9, "No prior placement on record; forwarding as new."

    # couldn't read any figure from the incoming text
    if incoming.parse_confidence < 0.4 or (
        incoming.highest_package_inr is None and incoming.average_package_inr is None):
        return DecisionLabel.UNCERTAIN, 0.4, "Could not read placement figures from incoming text."

    if changes:
        fields = ", ".join(c.field.replace("_package_inr", "") for c in changes)
        return DecisionLabel.CHANGED, 0.95, f"Package changed: {fields}."
    return DecisionLabel.NO_CHANGE, 0.95, "Packages match stored values."
