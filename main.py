import json

from utils.audio import extract_audio
from utils.transcription import transcribe
from utils.chunking import build_base_chunks, batch_chunks_by_time
from utils.translation import translate_texts
from utils.srt_gen import generate_srt
from utils.text_utils import clean_text, fix_translation
from utils.hindi_srt import generate_hindi_srt
from utils.idiom_detector import detect_idiom


def run_pipeline(video_path):
    print("🎬 Extracting audio...")
    extract_audio(video_path)

    print("🗣️ Transcribing...")
    segments = transcribe("audio.wav")

    with open("hindi_transcription.json", "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    print("✂️ Building chunks...")
    chunks = build_base_chunks(segments)

    hindi_srt = generate_hindi_srt(chunks)
    with open("hindi.srt", "w", encoding="utf-8") as f:
        f.write(hindi_srt)

    print("🧠 Detecting idioms...")

    idiom_logs = []

    for chunk in chunks:
        original_text = clean_text(chunk["text"])

        label, conf = detect_idiom(original_text)

        chunk["idiom_label"] = label
        chunk["idiom_conf"] = conf
        chunk["text"] = original_text

        idiom_logs.append({
            "text": original_text,
            "idiom_label": label,
            "confidence": round(conf, 4),
            "start": chunk["start"],
            "end": chunk["end"]
        })

    with open("idiom_predictions.json", "w", encoding="utf-8") as f:
        json.dump(idiom_logs, f, ensure_ascii=False, indent=2)

    print("🌍 Translating with routing...")

    all_translations = []
    prev_context = []
    translation_logs = []
    prompt_logs = []

    for batch in batch_chunks_by_time(chunks, max_duration=20):

        translated = [None] * len(batch)
        llm_inputs = []
        llm_indices = []

        # -----------------------
        # ROUTING
        # -----------------------
        for i, chunk in enumerate(batch):
            label = chunk.get("idiom_label")
            conf = chunk.get("idiom_conf")
            text = chunk["text"]

            # 🔥 Idiom path
            if label == "idiom" and conf > 0.9:
                idiom_prompt = f"""
                    You are a subtitle translator.

                    Convert Hindi idioms into their real meaning in English.

                    Examples:
                    हाथ धो बैठा → He lost the opportunity
                    दिल हार बैठा → He fell in love

                    Rules:
                    - Output ONLY one short sentence
                    - No explanation
                    - No literal translation
                    - Max 8 words

                    Hindi: {text}
                    English:
                    """

                result = translate_texts([idiom_prompt], raw_mode=True)

                raw = result["raw_output"]
                parsed = result["translations"][0]
                final = fix_translation(parsed)

                translated[i] = final

                prompt_logs.append({
                    "type": "idiom",
                    "input": text,
                    "prompt": idiom_prompt,
                    "raw_output": raw,
                    "final_output": final,
                    "confidence": conf
                })

            else:
                llm_inputs.append(text)
                llm_indices.append(i)

        # -----------------------
        # NORMAL TRANSLATION
        # -----------------------
        if llm_inputs:
            result = translate_texts(prev_context + llm_inputs)

            raw = result["raw_output"]
            parsed_outputs = result["translations"]
            parsed_outputs = parsed_outputs[-len(llm_inputs):]

            for idx, out in zip(llm_indices, parsed_outputs):
                final = fix_translation(out)
                translated[idx] = final

                prompt_logs.append({
                    "type": "normal",
                    "input": batch[idx]["text"],
                    "prompt": result["prompt"],
                    "raw_output": raw,
                    "final_output": final,
                    "confidence": batch[idx].get("idiom_conf")
                })

        # -----------------------
        # SAVE
        # -----------------------
        all_translations.extend(translated)

        for chunk, translation in zip(batch, translated):
            translation_logs.append({
                "hindi": chunk["text"],
                "translation": translation,
                "idiom_label": chunk.get("idiom_label"),
                "confidence": chunk.get("idiom_conf")
            })

        prev_context = [c["text"] for c in batch][-2:]

    with open("translation_logs.json", "w", encoding="utf-8") as f:
        json.dump(translation_logs, f, ensure_ascii=False, indent=2)

    with open("prompt_logs.json", "w", encoding="utf-8") as f:
        json.dump(prompt_logs, f, ensure_ascii=False, indent=2)

    print("🧾 Generating English subtitles...")
    srt_output = generate_srt(chunks, all_translations)

    with open("output.srt", "w", encoding="utf-8") as f:
        f.write(srt_output)

    print("✅ Done!")
    print("📄 Files generated:")
    print("   - idiom_predictions.json")
    print("   - translation_logs.json")
    print("   - prompt_logs.json")
    print("   - output.srt")


if __name__ == "__main__":
    run_pipeline("input2.mp4")