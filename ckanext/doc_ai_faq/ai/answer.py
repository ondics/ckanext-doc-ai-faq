"""Checks the AI answer: must be a JSON list of {question, answer} objects."""

import json
import re


def validate_faq(raw):
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (raw or "").strip())
    try:
        faq = json.loads(raw)
    except ValueError as e:
        raise ValueError(f"The AI answer is not valid JSON: {e}")
    if not isinstance(faq, list) or not all(
        isinstance(i, dict)
        and isinstance(i.get("question"), str)
        and i["question"].strip()
        and isinstance(i.get("answer"), str)
        and i["answer"].strip()
        for i in faq
    ):
        raise ValueError("The AI answer must be a list of {question, answer} objects")
    return faq
