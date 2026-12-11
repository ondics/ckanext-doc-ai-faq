"""Sysadmin page /ckan-admin/doc-ai-faq: shows and saves the AI settings."""

import ckan.plugins.toolkit as tk
from flask import Blueprint

from ckanext.doc_ai_faq.ai import prompt
from ckanext.doc_ai_faq.config.settings import SETTINGS, TOKEN, setting

doc_ai_faq = Blueprint("doc_ai_faq", __name__)


@doc_ai_faq.route("/ckan-admin/doc-ai-faq", methods=["GET", "POST"])
def admin():
    context = {"user": tk.current_user.name}
    try:
        tk.check_access("sysadmin", context)
    except tk.NotAuthorized:
        return tk.abort(403)

    if tk.request.method == "POST":
        data = {key: tk.request.form.get(key, "").strip() for key in SETTINGS}
        if not data[TOKEN]:
            del data[TOKEN]  # empty field keeps the stored token
        tk.get_action("config_option_update")(context, data)
        tk.h.flash_success(tk._("DOC-AI-FAQ settings saved."))
        return tk.redirect_to("doc_ai_faq.admin")

    values = {key: setting(key) or "" for key in SETTINGS}
    token_set = bool(values.pop(TOKEN))
    return tk.render(
        "doc_ai_faq/admin.html",
        {
            "values": values,
            "token_set": token_set,
            "default_prompt": prompt.default_prompt(tk.h.lang()),
        },
    )


def get_blueprints():
    return [doc_ai_faq]
