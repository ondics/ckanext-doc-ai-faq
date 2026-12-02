"""Template helpers for the dataset page: the stored FAQ and the "being generated" hint."""

from ckan.lib import jobs as ckan_jobs
from rq.job import Job

from ckanext.doc_ai_faq.ai.answer import validate_faq
from ckanext.doc_ai_faq.config.settings import MODEL, setting
from ckanext.doc_ai_faq.dataset.extras import FAQ_KEY, get_extra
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


def get_helpers():
    return {
        "doc_ai_faq_items": doc_ai_faq_items,
        "doc_ai_faq_pending": doc_ai_faq_pending,
        "doc_ai_faq_current_model": doc_ai_faq_current_model,
    }
