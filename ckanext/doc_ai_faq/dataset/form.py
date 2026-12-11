"""Saves the DOC-AI-FAQ box of the dataset form (templates/doc_ai_faq/form.html) as extras."""

import json
import re

import ckan.plugins.toolkit as tk

from ckanext.doc_ai_faq.dataset import trigger
from ckanext.doc_ai_faq.dataset.extras import (
    ERROR_KEY,
    FAQ_KEY,
    QUESTIONS_KEY,
    RESOURCE_KEY,
)

PREFIX = "doc_ai_faq_"
FORM_KEYS = ("resource", "questions", "items", "regenerate", "remove", "pick")  # pick: dropdown, unused


@tk.chained_action
def package_update(original_action, context, data_dict):
    # in place: after a validation error the form shows data_dict again, then with the new extras
    form = {k: data_dict.pop(PREFIX + k) for k in FORM_KEYS if PREFIX + k in data_dict}
    if "items" in form or "questions" in form:  # sent by the box, not a partial API call
        data_dict["extras"], context[trigger.REGENERATE_FLAG] = apply_form(
            data_dict.get("extras") or [], form
        )
    return original_action(context, data_dict)


def apply_form(extras, form):
    """Returns the new extras and whether the AI has to run although a FAQ is stored."""
    extras = [e for e in extras if e.get("key") not in (RESOURCE_KEY, QUESTIONS_KEY, FAQ_KEY)]
    if "items" in form:  # FAQ set up: one row per question with its answer
        rows = [
            ((r.get("question") or "").strip(), (r.get("answer") or "").strip())
            for r in form["items"]
            if not r.get("deleted")
        ]
    else:  # first setup: one question per line, a leading * is allowed
        rows = [
            (re.sub(r"^\*\s*", "", line.strip()), "")
            for line in (form.get("questions") or "").splitlines()
        ]
    rows = [(q, a) for q, a in rows if q]
    if form.get("remove") or not rows:
        return [e for e in extras if e.get("key") != ERROR_KEY], False

    faq = [{"question": q, "answer": a} for q, a in rows if a]
    extras += [
        {"key": RESOURCE_KEY, "value": (form.get("resource") or "").strip()},
        {"key": QUESTIONS_KEY, "value": "\n".join(f"* {q}" for q, _ in rows)},
    ]
    if faq:
        extras.append({"key": FAQ_KEY, "value": json.dumps(faq, ensure_ascii=False)})
    # a question without answer (new or never answered) needs the AI
    return extras, bool(form.get("regenerate")) or len(faq) < len(rows)
