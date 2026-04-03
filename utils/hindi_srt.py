import srt
from datetime import timedelta


def generate_hindi_srt(chunks):
    subtitles = []

    for i, chunk in enumerate(chunks):
        subtitles.append(srt.Subtitle(
            index=i+1,
            start=timedelta(seconds=chunk["start"]),
            end=timedelta(seconds=chunk["end"]),
            content=chunk["text"].strip()
        ))

    return srt.compose(subtitles)