from __future__ import annotations
import json

NORMALIZER_SYSTEM = """
You extract placement figures from raw text into strict JSON.
Rules:
- Do NOT invent values. If a field is absent, use null.
- Convert to plain INR: "50 LPA"=5000000, "12 lakh"=1200000, "1.2 Cr"=12000000.
- highest_package_inr = highest/top package. average_package_inr = average/mean package.
Output ONLY: {"highest_package_inr": number|null, "average_package_inr": number|null, "parse_confidence": 0..1}
""".strip()


def build_normalizer_prompt(raw_text, college_id):
    user = {"college_id": college_id, "raw_text": raw_text}
    return [{"role": "system", "content": NORMALIZER_SYSTEM},
            {"role": "user", "content": json.dumps(user, ensure_ascii=False)}]
