import re

IDIOM_MAP = {
    
}


def clean_text(text):
    text = text.strip()

    # remove extra spaces
    text = re.sub(r"\s+", " ", text)

    return text


def fix_translation(text):
    lower = text.lower()

    for k, v in IDIOM_MAP.items():
        if k in lower:
            return v

    return text