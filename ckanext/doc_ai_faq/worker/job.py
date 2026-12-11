"""Background job run by `ckan jobs worker`: dataset -> document text -> AI -> checked FAQ -> saved."""

import json
import logging

import ckan.plugins.toolkit as tk

from ckanext.doc_ai_faq.ai import answer, client
from ckanext.doc_ai_faq.config.settings import ENDPOINT, MODEL, setting
from ckanext.doc_ai_faq.dataset.extras import (
    ERROR_KEY,
    FAQ_KEY,
    QUESTIONS_KEY,
    RESOURCE_KEY,
    find_resource,
    get_extra,
    parse_questions,
)
from ckanext.doc_ai_faq.document import reader

log = logging.getLogger(__name__)

SKIP_FLAG = "doc_ai_faq_skip"

# stored instead of a text, templates/doc_ai_faq/faq.html shows it translated
TOO_LARGE = "document_too_large"


def job_title(pkg_id):
    return f"doc-ai-faq {pkg_id}"


def generate_faq(pkg_id):
    show = tk.get_action("package_show")
    pkg = show({"ignore_auth": True}, {"id": pkg_id})
    questions = parse_questions(get_extra(pkg, QUESTIONS_KEY))
    res = find_resource(pkg, get_extra(pkg, RESOURCE_KEY))
    if not questions or not res:
        log.info("doc-ai-faq: nothing to do for dataset %s", pkg_id)
        return
    if not setting(ENDPOINT) or not setting(MODEL):
        raise ValueError("doc-ai-faq: AI endpoint or model not configured")


    try:
        faq = answer.validate_faq(client.ask_llm(questions, reader.read_text(res)))
    except Exception as e:
        try:
            _save_extras(pkg_id, {ERROR_KEY: _describe(e)})
        except Exception:
            log.exception("doc-ai-faq: could not store error for dataset %s", pkg_id)
        raise  # job still fails, so it stays in the worker log and failed registry

    _save_extras(pkg_id, {FAQ_KEY: json.dumps(faq, ensure_ascii=False), ERROR_KEY: None})
    log.info("doc-ai-faq: saved %d answers for dataset %s", len(faq), pkg_id)


def _describe(e):
    body = getattr(getattr(e, "response", None), "text", None) or ""
    return TOO_LARGE if "context_length_exceeded" in body else str(e)


def _save_extras(pkg_id, values):
    """Sets the given extras (None removes one) without starting a new job."""
    # re-read: the dataset may have been edited during the LLM call
    pkg = tk.get_action("package_show")({"ignore_auth": True}, {"id": pkg_id})
    extras = [e for e in pkg.get("extras", []) if e["key"] not in values]
    extras += [{"key": k, "value": v} for k, v in values.items() if v is not None]
    site_user = tk.get_action("get_site_user")({"ignore_auth": True}, {})
    tk.get_action("package_patch")(
        {"user": site_user["name"], "ignore_auth": True, SKIP_FLAG: True},
        {"id": pkg["id"], "extras": extras},
    )
