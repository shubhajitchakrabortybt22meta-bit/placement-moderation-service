from __future__ import annotations
import json
from openai import OpenAI
from app.config import get_settings

_client = None
def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(api_key=get_settings().OPENAI_API_KEY)
    return _client


def gpt_json(messages, model=None):
    s = get_settings()
    resp = _get_client().chat.completions.create(
        model=model or s.OPENAI_MODEL, temperature=0,
        response_format={"type": "json_object"}, messages=messages)
    return json.loads(resp.choices[0].message.content or "{}")
