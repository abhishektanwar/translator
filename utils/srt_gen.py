import srt
from datetime import timedelta

def generate_srt(chunks, translations):
    subtitles = []

    for i, (chunk, text) in enumerate(zip(chunks, translations)):
        subtitles.append(srt.Subtitle(
            index=i+1,
            start=timedelta(seconds=chunk["start"]),
            end=timedelta(seconds=chunk["end"]),
            content=text.strip()
        ))

    return srt.compose(subtitles)