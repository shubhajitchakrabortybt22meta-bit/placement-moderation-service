from __future__ import annotations
import json
from app.llm import gpt_json
from app.schema import PlacementData

DISTILL_PLACEMENT_SYSTEM = """
You read raw, messy college PLACEMENT text (scraped) and extract two figures. Return strict JSON.

STEP 1 - copy the exact substring for each figure BEFORE converting:
- highest_raw: the exact text of the highest/top package as written (e.g. "50 LPA", "45 lakh", "0 LPA").
- average_raw: the exact text of the average/mean package as written.
If a figure is absent, use "" for its raw.

STEP 2 - convert each raw to plain INR, reading EVERY digit exactly as written:
- "50 LPA" = 5000000. "45 LPA" = 4500000. "12 LPA" = 1200000. "11.5 lakh" = 1150000. "1.2 Cr" = 12000000.
- Do NOT round or alter the number. Preserve the exact digits from the raw substring.

STEP 3 - unreported handling:
- If a raw is "0", "0 LPA", "N/A", "-", "TBD", or blank -> that figure's INR is null (NOT 0).
- is_interim: true if the text signals interim / provisional / not-final placement.

Never invent a value not present in the text.

Output ONLY:
{"highest_raw": string, "highest_package_inr": number|null,
 "average_raw": string, "average_package_inr": number|null,
 "is_interim": true|false, "parse_confidence": 0..1}
""".strip()


def normalize_distill_placement(placement_text: str, college_id: str, debug: bool = False):
    messages = [
        {"role": "system", "content": DISTILL_PLACEMENT_SYSTEM},
        {"role": "user", "content": json.dumps({"college_id": college_id, "placement_text": placement_text})},
    ]
    data = gpt_json(messages)
    if not isinstance(data, dict):
        data = {}
    if debug:
        print("  raw seen -> highest:", repr(data.get("highest_raw")), "| average:", repr(data.get("average_raw")))
    pd = PlacementData(
        college_id=college_id,
        highest_package_inr=data.get("highest_package_inr"),
        average_package_inr=data.get("average_package_inr"),
        parse_confidence=float(data.get("parse_confidence") or 0.5),
    )
    return pd, bool(data.get("is_interim", False))
