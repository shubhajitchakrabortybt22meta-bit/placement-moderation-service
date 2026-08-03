from __future__ import annotations
from typing import Optional, Dict, List, Any
from pydantic import BaseModel, ConfigDict, Field, field_validator


class DistillPlacementEvent(BaseModel):
    """Raw placement-change document from Distill (Mongo shape). One doc may carry multiple tags."""
    model_config = ConfigDict(extra="ignore")

    unique_id: str
    id: int
    id_type: str = "college"
    rag_tag: str = ""                                  # e.g. "COURSES,PLACEMENT"
    rag_change: Dict[str, Any] = Field(default_factory=dict)
    finetuned_status: Optional[str] = None
    finetuned_reason: Optional[str] = None
    finetuned_tags: List[str] = Field(default_factory=list)

    @field_validator("id", mode="before")
    @classmethod
    def _coerce_id(cls, v):
        return int(v) if v is not None else v

    @property
    def event_id(self) -> str:
        return str(self.unique_id)

    @property
    def college_id(self) -> str:
        return str(self.id)

    @property
    def tags(self) -> List[str]:
        return [t.strip().upper() for t in self.rag_tag.split(",") if t.strip()]

    @property
    def placement_text(self) -> str:
        """The PLACEMENT blob, whatever the key casing."""
        for k, v in self.rag_change.items():
            if k.strip().upper() == "PLACEMENT" and isinstance(v, str):
                return v
        return ""

    @property
    def other_tags_present(self) -> List[str]:
        """Non-placement signals in the same doc (e.g. COURSES) — logged, not processed."""
        return [k.strip().upper() for k in self.rag_change.keys()
                if k.strip().upper() != "PLACEMENT"]

    def is_placement_event(self) -> bool:
        return "PLACEMENT" in self.tags and bool(self.placement_text)
