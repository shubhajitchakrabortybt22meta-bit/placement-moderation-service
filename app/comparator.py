from __future__ import annotations
from typing import List
from app.schema import PlacementData, FieldChange
from app.config import get_settings

_FIELDS = ["highest_package_inr", "average_package_inr"]


def compare(incoming: PlacementData, known: PlacementData) -> List[FieldChange]:
    """Per-field compare within tolerance. Only fields present on the incoming side count."""
    tol = get_settings().ROUNDING_TOLERANCE_INR
    changes: List[FieldChange] = []
    for f in _FIELDS:
        inc = getattr(incoming, f)
        kn = getattr(known, f)
        if inc is None:
            continue                      # scraped text didn't mention this field
        if kn is None:
            changes.append(FieldChange(field=f, old_value=None, new_value=inc))
        elif abs(inc - kn) > tol:
            changes.append(FieldChange(field=f, old_value=kn, new_value=inc))
    return changes
