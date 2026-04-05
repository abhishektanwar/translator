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

def normalize_hindi(text):

    text = text.strip()

    # remove weird unicode / garbage
    text = re.sub(r"[^\u0900-\u097F\s]", "", text)

    # collapse repeated words
    text = re.sub(r"(लव\s*){3,}", "लव", text)

    return text