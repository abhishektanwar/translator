import re


def clean_text(text):
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def fix_translation(text):
    text = str(text)

    # remove explanations
    text = re.sub(r"\(.*?\)", "", text)

    # keep first line only
    text = text.split("\n")[0]

    # remove multiple sentences
    text = text.split(". ")[0]

    return text.strip()