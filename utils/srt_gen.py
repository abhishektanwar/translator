import srt
from datetime import timedelta


def split_text(text, max_chars=40):
    if len(text) <= max_chars:
        return text

    words = text.split()
    lines = []
    current = ""

    for word in words:
        if len(current) + len(word) + 1 <= max_chars:
            current += " " + word if current else word
        else:
            lines.append(current)
            current = word

    if current:
        lines.append(current)

    return "\n".join(lines[:2])  # max 2 lines


def generate_srt(chunks, translations):
    subtitles = []

    for i, (chunk, text) in enumerate(zip(chunks, translations)):
        subtitles.append(srt.Subtitle(
            index=i+1,
            start=timedelta(seconds=chunk["start"]),
            end=timedelta(seconds=chunk["end"]),
            content=split_text(text.strip())
        ))

    return srt.compose(subtitles)