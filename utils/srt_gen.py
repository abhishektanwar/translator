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

    return "\n".join(lines[:2])


def generate_srt(chunks, translations):
    subtitles = []

    for i, (chunk, text) in enumerate(zip(chunks, translations)):
        hindi = chunk["text"].strip()
        english = split_text(text.strip())

        # 🔥 Combine Hindi + English
        content = f"{hindi}\n{english}"

        subtitles.append(srt.Subtitle(
            index=i+1,
            start=timedelta(seconds=float(chunk["start"])),
            end=timedelta(seconds=float(chunk["end"])),
            content=content
        ))

    return srt.compose(subtitles)