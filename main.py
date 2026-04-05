import json

from utils.audio import extract_audio
from utils.transcription import transcribe
from utils.chunking import build_base_chunks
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

    # ✅ Save raw Hindi transcription
    with open("hindi_transcription.json", "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    print("✂️ Building chunks (pause-based)...")
    chunks = build_base_chunks(segments)

    print("🌍 Chunks:", chunks[:5])  # debug preview

    # ✅ Save Hindi subtitles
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
        chunk["original_text"] = original_text  # 🔥 keep clean version

        idiom_logs.append({
            "text": original_text,
            "idiom_label": label,
            "confidence": round(conf, 4),
            "start": float(chunk["start"]),
            "end": float(chunk["end"])
        })

    with open("idiom_predictions.json", "w", encoding="utf-8") as f:
        json.dump(idiom_logs, f, ensure_ascii=False, indent=2)

    print("🌍 Translating (idiom-aware)...")

    all_translations = []
    translation_logs = []
    prompt_logs = []

    # 🚨 IMPORTANT: NO batching — 1 chunk = 1 translation
    for chunk in chunks:
        text = chunk["original_text"]

        # 🔥 Idiom-specific prompt
        if chunk["idiom_label"] == "idiom" and chunk["idiom_conf"] > 0.75:
            prompt = f"""
You are a subtitle translator.

Convert Hindi idioms into their real meaning in English.

Examples:
हाथ धो बैठा → He lost the opportunity
नाक कट जाएगी → I will be humiliated

Rules:
- Output ONLY one short sentence
- No explanation
- No literal translation
- Max 8 words

Hindi: {text}
English:
"""
            result = translate_texts([prompt], raw_mode=True)

        else:
            prompt = f"""
Translate this Hindi sentence into natural spoken English.

Rules:
- Keep it conversational
- Do NOT translate word-by-word
- Output ONLY the translation

Hindi: {text}
English:
"""
            result = translate_texts([prompt], raw_mode=True)

        translated = fix_translation(result["translations"][0])

        all_translations.append(translated)

        # 🔥 Logging
        translation_logs.append({
            "hindi": text,
            "translation": translated,
            "idiom_label": chunk["idiom_label"],
            "confidence": chunk["idiom_conf"]
        })

        prompt_logs.append({
            "prompt": result["prompt"],
            "raw_output": result["raw_output"]
        })

    # ✅ Save logs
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
    print("   - hindi_transcription.json")
    print("   - hindi.srt")
    print("   - idiom_predictions.json")
    print("   - translation_logs.json")
    print("   - prompt_logs.json")
    print("   - output.srt")


if __name__ == "__main__":
    run_pipeline("input1.mp4")