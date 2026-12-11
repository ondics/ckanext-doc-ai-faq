"""What is sent to the AI: admin prompt + fixed JSON format, then document and questions."""

DEFAULT_PROMPTS = {
    "de": (
        "Agiere als Experte für Dokumentzusammenfassungen in einem Open-Data-Portal.\n"
        "Beantworte die nachfolgenden Fragen präzise, so kurz wie möglich und ohne Hinzunahme weiterer Quellen.\n"
        "Die Antwortlänge soll zwischen 50 und 200 Wörtern liegen. "
        "Die Antwortsprache soll sich an der Sprache der Frage orientieren.\n"
        "Wenn keine Antwort auf eine Frage gegeben werden kann, antworte mit: "
        '"Dazu können im Dokument keine Aussagen gefunden werden."'
    ),
    "en": (
        "Act as an expert for document summaries in an open data portal.\n"
        "Answer the following questions precisely, as briefly as possible and without using any other sources.\n"
        "Each answer should be between 50 and 200 words long. "
        "Answer in the language of the question.\n"
        "If a question cannot be answered, reply with: "
        '"The document contains no information on this."'
    ),
}


def default_prompt(lang):
    return DEFAULT_PROMPTS.get((lang or "en")[:2], DEFAULT_PROMPTS["en"])


FORMAT_INSTRUCTION = (
    "Gib ausschließlich ein JSON-Array ohne weiteren Text zurück, "
    "ein Objekt pro Frage in der gegebenen Reihenfolge: "
    '[{"question": "<Frage>", "answer": "<Antwort>"}]'
)


def build_messages(admin_prompt, questions, text):
    return [
        {"role": "system", "content": f"{admin_prompt}\n\n{FORMAT_INSTRUCTION}"},
        {
            "role": "user",
            "content": "Dokument:\n"
            + text
            + "\n\nFragen:\n"
            + "\n".join(f"* {q}" for q in questions),
        },
    ]
