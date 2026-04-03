def build_base_chunks(segments):
    chunks = []

    for seg in segments:
        text = seg["text"].strip()

        if not text:
            continue

        chunks.append({
            "start": seg["start"],
            "end": seg["end"],
            "text": text
        })

    return chunks


def batch_chunks_by_time(chunks, max_duration=20):
    """
    Groups chunks into ~20 second windows
    """
    batch = []
    start_time = None

    for chunk in chunks:
        if not batch:
            batch.append(chunk)
            start_time = chunk["start"]
            continue

        duration = chunk["end"] - start_time

        if duration <= max_duration:
            batch.append(chunk)
        else:
            yield batch
            batch = [chunk]
            start_time = chunk["start"]

    if batch:
        yield batch