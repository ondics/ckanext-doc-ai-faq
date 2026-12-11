"""Reads the text of a resource (PDF or plain text) so it can be sent to the AI."""

import io

import requests
from ckan.lib import uploader
from pypdf import PdfReader


def read_text(res):
    if res.get("url_type") == "upload":
        # shortcut: local filesystem storage only, extend when cloud storage (s3 etc.) is used
        with open(uploader.get_resource_uploader(res).get_path(res["id"]), "rb") as f:
            data = f.read()
    else:
        r = requests.get(res["url"], timeout=60)
        r.raise_for_status()
        data = r.content
    if data.startswith(b"%PDF"):
        return "\n".join(
            page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages
        )
    if b"\0" in data[:1024]:
        raise ValueError(
            f"Resource {res['id']} is a binary file other than PDF. Only PDF and text files can be read."
        )
    return data.decode("utf-8", errors="replace")
