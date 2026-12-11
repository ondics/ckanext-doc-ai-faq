"""Sysadmin page /ckan-admin/doc-ai-faq: shows and saves the AI settings."""

import ckan.plugins.toolkit as tk
import requests
from flask import Blueprint

from ckanext.doc_ai_faq.ai import client, prompt
from ckanext.doc_ai_faq.config.settings import ENDPOINT, MODEL, SETTINGS, TOKEN, setting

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
        if "check" in tk.request.form:
            _check_connection()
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


def _check_connection():
    """Flashes whether the saved endpoint answers and knows the saved model."""
    if not setting(ENDPOINT) or not setting(MODEL):
        tk.h.flash_error(tk._("Enter the AI endpoint and the AI model first."))
        return
    try:
        client.check_connection()
    except requests.Timeout:
        tk.h.flash_error(tk._("The AI endpoint did not answer within 30 seconds."))
    except requests.ConnectionError:
        tk.h.flash_error(tk._("Cannot reach the AI endpoint. Check the address."))
    except Exception as e:  # HTTP errors carry the provider's reason, e.g. unknown model or wrong token
        tk.h.flash_error(tk._("Connection test failed: %(error)s") % {"error": e})
    else:
        tk.h.flash_success(tk._("Connection test passed: the model %(model)s answered.") % {"model": setting(MODEL)})


def get_blueprints():
    return [doc_ai_faq]
