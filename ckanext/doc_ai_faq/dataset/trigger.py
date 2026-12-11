"""Decides when a dataset change starts a FAQ job. Called by the plugin hooks."""

from typing import Any

import ckan.plugins.toolkit as tk
from ckan import model
from sqlalchemy import event

from ckanext.doc_ai_faq.dataset.extras import (
    FAQ_KEY,
    QUESTIONS_KEY,
    get_extra,
    is_skipped,
)
from ckanext.doc_ai_faq.worker import job

# set by dataset/form.py: run the AI although a FAQ is stored
REGENERATE_FLAG = "doc_ai_faq_regenerate"


def on_dataset_change(context, pkg_dict):
    if (
        context.get(job.SKIP_FLAG)
        or is_skipped(pkg_dict)
        or not get_extra(pkg_dict, QUESTIONS_KEY)
        or (get_extra(pkg_dict, FAQ_KEY) and not context.get(REGENERATE_FLAG))
    ):
        return
    pkg_id: Any = pkg_dict.get("id") or pkg_dict["name"]
    # Enqueue after commit: this hook runs inside the transaction and uploads are written after it.
    event.listen(
        target=model.Session(),
        identifier="after_commit",
        fn=lambda session: tk.enqueue_job(
            fn=job.generate_faq,
            args=[pkg_id],
            title=job.job_title(pkg_id),
            rq_kwargs={"timeout": 600},
        ),
        once=True,
    )
