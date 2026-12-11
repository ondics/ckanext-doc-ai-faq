"""Template helpers for the dataset page (stored FAQ, "being generated" hint) and the dataset form box."""

import ckan.plugins.toolkit as tk
from ckan.lib import jobs as ckan_jobs
from rq.job import Job

from ckanext.doc_ai_faq.ai.answer import validate_faq
from ckanext.doc_ai_faq.config.settings import MODEL, setting
from ckanext.doc_ai_faq.dataset.extras import (
    ALL_KEYS,
    FAQ_KEY,
    QUESTIONS_KEY,
    RESOURCE_KEY,
    find_resource,
    get_extra,
    parse_questions,
)
from ckanext.doc_ai_faq.worker.job import job_title


def doc_ai_faq_items(pkg):
    try:
        return validate_faq(get_extra(pkg, FAQ_KEY))
    except ValueError:
        return []


def doc_ai_faq_pending(pkg_id):
    # shortcut: scans all queued and running jobs per page view, fine for small queues
    queue = ckan_jobs.get_queue()
    ids = queue.job_ids + queue.started_job_registry.get_job_ids()
    return any(
        j and j.meta.get("title") == job_title(pkg_id)
        for j in Job.fetch_many(ids, connection=queue.connection)
    )


def doc_ai_faq_current_model(pkg):
    return setting(MODEL)


def doc_ai_faq_form(data):
    """State of the box in the dataset form (templates/doc_ai_faq/form.html)."""
    # package_show, not data: after a validation error data holds only the form fields
    resources = (
        tk.get_action("package_show")({}, {"id": data["id"]})["resources"]
        if data.get("id")
        else []
    )
    ref = get_extra(data, RESOURCE_KEY)
    res = find_resource({"resources": resources}, ref)
    return {
        "resources": resources,
        "resource": ref,
        "resource_name": (res.get("name") or res["id"]) if res else ref,  # deleted resource: stored reference
        # no FAQ yet (job running or failed): the questions without answers
        "rows": doc_ai_faq_items(data)
        or [{"question": q, "answer": ""} for q in parse_questions(get_extra(data, QUESTIONS_KEY))],
    }


def get_helpers():
    return {
        "doc_ai_faq_items": doc_ai_faq_items,
        "doc_ai_faq_pending": doc_ai_faq_pending,
        "doc_ai_faq_current_model": doc_ai_faq_current_model,
        "doc_ai_faq_form": doc_ai_faq_form,
        "doc_ai_faq_extra_keys": lambda: ALL_KEYS,
    }
