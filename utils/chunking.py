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


def batch_chunks(chunks, batch_size=4):
    """
    Groups chunks into batches for context-aware translation.

    Example:
    [1,2,3,4,5,6] → [[1,2,3,4], [5,6]]
    """
    for i in range(0, len(chunks), batch_size):
        yield chunks[i:i + batch_size]