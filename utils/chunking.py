def build_base_chunks(segments, pause_threshold=0.2):
    """
    Splits speech into chunks using pauses between words
    """

    chunks = []

    for seg in segments:
        print(segments[0].keys())
        words = seg.get("words", [])

        # fallback if word timestamps missing
        if not words:
            chunks.append({
                "start": float(seg["start"]),
                "end": float(seg["end"]),
                "text": seg["text"].strip()
            })
            continue

        current_chunk_words = []
        chunk_start = words[0]["start"]

        for i in range(len(words)):
            word = words[i]
            current_chunk_words.append(word["word"])

            # last word case
            if i == len(words) - 1:
                chunk_text = " ".join(current_chunk_words).strip()

                chunks.append({
                    "start": float(chunk_start),
                    "end": float(word["end"]),
                    "text": chunk_text
                })
                break

            next_word = words[i + 1]
            gap = next_word["start"] - word["end"]

            # 🔥 split on pause
            if gap > pause_threshold:
                chunk_text = " ".join(current_chunk_words).strip()

                chunks.append({
                    "start": float(chunk_start),
                    "end": float(word["end"]),
                    "text": chunk_text
                })

                # reset
                current_chunk_words = []
                chunk_start = next_word["start"]

    return chunks


def build_base_chunks(segments, pause_threshold=0.12):
    import re

    chunks = []

    for seg in segments:
        words = seg.get("words", [])

        if not words:
            chunks.append({
                "start": float(seg["start"]),
                "end": float(seg["end"]),
                "text": seg["text"].strip()
            })
            continue

        current_words = []
        chunk_start = words[0]["start"]

        for i in range(len(words)):
            word_obj = words[i]
            word = word_obj["word"]

            clean_word = word.strip().replace(",", "").replace("।", "")

            current_words.append(word)

            is_last = i == len(words) - 1

            if not is_last:
                next_word = words[i + 1]
                gap = next_word["start"] - word_obj["end"]
            else:
                gap = 0

            should_split = False

            # pause
            if gap > pause_threshold:
                should_split = True

            # punctuation
            if re.search(r"[,.?!]$", word):
                should_split = True

            # connectors
            # if clean_word in ["पर", "तो", "और"]:
            #     should_split = True

            # last
            if is_last:
                should_split = True

            if should_split:
                chunk_text = " ".join(current_words).strip()

                chunks.append({
                    "start": float(chunk_start),
                    "end": float(word_obj["end"]),
                    "text": chunk_text
                })

                current_words = []

                if not is_last:
                    chunk_start = words[i + 1]["start"]

    return chunks