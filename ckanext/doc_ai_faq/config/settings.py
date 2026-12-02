"""Admin settings from the DOC-AI-FAQ tab: their keys and how to read them."""

from ckan import model
from ckan.plugins.toolkit import config

ENDPOINT = "ckanext.doc_ai_faq.endpoint"
TOKEN = "ckanext.doc_ai_faq.token"
MODEL = "ckanext.doc_ai_faq.model"
PROMPT = "ckanext.doc_ai_faq.prompt"

SETTINGS = (ENDPOINT, TOKEN, MODEL, PROMPT)


def setting(key):
    # system_info, not config: the worker process never sees config_option_update calls of the web process
    return model.get_system_info(key) or config.get(key)
