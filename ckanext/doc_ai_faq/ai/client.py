"""Calls the OpenAI-compatible chat completions endpoint configured in the admin tab."""

import logging

from ckan.plugins.toolkit import config
from requests import HTTPError, Response, post

from ckanext.doc_ai_faq.ai import prompt
from ckanext.doc_ai_faq.config.settings import ENDPOINT, MODEL, PROMPT, TOKEN, setting

log = logging.getLogger(__name__)


def ask_llm(questions, text):
    r: Response = post(
        url=setting(key=ENDPOINT),
        headers={"Authorization": f"Bearer {setting(TOKEN)}"},
        json={
            "model": setting(MODEL),
            "messages": prompt.build_messages(
                setting(PROMPT)
                or prompt.default_prompt(config.get("ckan.locale_default")),
                questions,
                text,
            ),
        },
        timeout=300,
    )
    if not r.ok:
        # raise_for_status drops the body, which holds the reason (unknown model, context too long, ...)
        log.error(
            "doc-ai-faq: LLM call failed: HTTP %s, model=%r, document_chars=%d, questions=%d, body=%s",
            r.status_code, setting(MODEL), len(text), len(questions), r.text[:2000],
        )
        try:
            reason = r.json()["error"]["message"]
        except (ValueError, KeyError, TypeError):
            reason = r.text[:500]
        raise HTTPError(f"AI request failed (HTTP {r.status_code}): {reason}", response=r)
    return r.json()["choices"][0]["message"]["content"]
