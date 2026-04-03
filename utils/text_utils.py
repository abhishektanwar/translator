import re

IDIOM_MAP = {
    # You can expand this over time
    "i not know": "I don’t know",
    "what doing you": "What are you doing?"
}


def clean_text(text):
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def fix_translation(text):
    # 🔥 Handle list safely
    if isinstance(text, list):
        text = " ".join(map(str, text))

    if not isinstance(text, str):
        text = str(text)

    lower = text.lower()

    for k, v in IDIOM_MAP.items():
        if k in lower:
            return v

    return text