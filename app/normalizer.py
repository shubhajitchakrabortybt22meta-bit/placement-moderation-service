from __future__ import annotations
from app.prompts import build_normalizer_prompt
from app.llm import gpt_json
from app.schema import PlacementData

_FIELDS = {"highest_package_inr", "average_package_inr", "parse_confidence"}


def normalize(raw_text: str, college_id: str) -> PlacementData:
    raw = gpt_json(build_normalizer_prompt(raw_text, college_id))
    data = {k: v for k, v in raw.items() if k in _FIELDS} if isinstance(raw, dict) else {}
    data["college_id"] = college_id
    return PlacementData.model_validate(data)
