"""Dataset extras this extension reads (questions, resource) and writes (faq)."""

import re

QUESTIONS_KEY = "doc-ai-questions"
RESOURCE_KEY = "doc-ai-resource"
FAQ_KEY = "doc-ai-faq"
ERROR_KEY = "doc-ai-error"  # last failure, shown to dataset editors
SKIP_KEY = "doc_ai_faq_skip"  # set by the user: no AI run for this dataset

ALL_KEYS = (QUESTIONS_KEY, RESOURCE_KEY, FAQ_KEY, ERROR_KEY, SKIP_KEY)


def get_extra(pkg, key):
    return next((e["value"] for e in pkg.get("extras") or [] if e["key"] == key), None)


def is_skipped(pkg):
    # "false"/"0"/"nein" etc. mean the key is there but switched off
    value = (get_extra(pkg, SKIP_KEY) or "").strip().lower()
    return value not in ("", "0", "false", "no", "nein")


def parse_questions(text):
    return [
        q.strip()
        for q in re.split(r"^\s*\*", text or "", flags=re.MULTILINE)[1:]
        if q.strip()
    ]


def find_resource(pkg, ref):
    ref = (ref or "").strip()
    return next(
        (
            r
            for r in pkg.get("resources", [])
            if ref and ref in (r["id"], r.get("name"))
        ),
        None,
    )
