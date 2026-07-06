from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class DecisionLabel(str, Enum):
    NO_CHANGE = "NO_CHANGE"
    CHANGED = "CHANGED"
    NEW = "NEW"
    UNCERTAIN = "UNCERTAIN"


class RouteAction(str, Enum):
    FORWARD = "FORWARD"
    SUPPRESS = "SUPPRESS"


class PlacementData(BaseModel):
    """Canonical placement record — both sides normalize to this."""
    model_config = ConfigDict(extra="forbid")
    college_id: str
    highest_package_inr: Optional[float] = Field(default=None, ge=0)
    average_package_inr: Optional[float] = Field(default=None, ge=0)
    parse_confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    notes: Optional[str] = None


class FieldChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    field: str
    old_value: Optional[float] = None
    new_value: Optional[float] = None

    def pct_change(self) -> Optional[float]:
        if self.old_value in (None, 0) or self.new_value is None:
            return None
        return (self.new_value - self.old_value) / self.old_value


class PlacementEvent(BaseModel):
    """Inbound from Distill."""
    model_config = ConfigDict(extra="forbid")
    event_id: str
    college_id: str
    source_url: Optional[str] = None
    raw_text: str
    detected_at: datetime = Field(default_factory=datetime.utcnow)


class ModerationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_id: str
    college_id: str
    label: DecisionLabel
    action: RouteAction
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str
    review_recommended: bool = False
    changes: List[FieldChange] = Field(default_factory=list)
