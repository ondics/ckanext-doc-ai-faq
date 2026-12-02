"""What is sent to the AI: admin prompt + fixed JSON format, then document and questions."""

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
