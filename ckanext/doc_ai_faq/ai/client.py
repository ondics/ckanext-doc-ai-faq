"""Calls the OpenAI-compatible chat completions endpoint configured in the admin tab."""

import logging

from ckan.plugins.toolkit import config
from requests import HTTPError, Response, post

from ckanext.doc_ai_faq.ai import prompt
from ckanext.doc_ai_faq.config.settings import ENDPOINT, MODEL, PROMPT, TOKEN, setting

log = logging.getLogger(__name__)


def ask_llm(questions, text):
    messages = prompt.build_messages(
        setting(PROMPT) or prompt.default_prompt(config.get("ckan.locale_default")),
        questions,
        text,
    )
    return _chat(messages, 300, f"document_chars={len(text)}, questions={len(questions)}")


def check_connection():
    """Tiny request with the saved settings, for the connection test in the admin tab."""
    return _chat([{"role": "user", "content": "Reply with OK."}], 30)


def _chat(messages, timeout, log_detail=""):
    r: Response = post(
        url=setting(key=ENDPOINT),
        headers={"Authorization": f"Bearer {setting(TOKEN)}"},
        json={"model": setting(MODEL), "messages": messages},
        timeout=timeout,
    )
    if not r.ok:
        # raise_for_status drops the body, which holds the reason (unknown model, context too long, ...)
        log.error(
            "doc-ai-faq: LLM call failed: HTTP %s, model=%r, %s body=%s",
            r.status_code, setting(MODEL), log_detail, r.text[:2000],
        )
        try:
            reason = r.json()["error"]["message"]
        except (ValueError, KeyError, TypeError):
            reason = r.text[:500]
        raise HTTPError(f"AI request failed (HTTP {r.status_code}): {reason}", response=r)
    try:
        return r.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        raise ValueError(f"The AI endpoint answered, but not in the chat completions format: {r.text[:200]}")
