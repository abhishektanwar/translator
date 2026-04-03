import json

from utils.audio import extract_audio
from utils.transcription import transcribe
from utils.chunking import build_base_chunks, batch_chunks_by_time
from utils.translation import translate_texts
from utils.srt_gen import generate_srt
from utils.text_utils import clean_text, fix_translation
from utils.hindi_srt import generate_hindi_srt


def run_pipeline(video_path):
    print("🎬 Extracting audio...")
    extract_audio(video_path)

    print("🗣️ Transcribing...")
    segments = transcribe("audio.wav")

    # ✅ Save raw Hindi transcription (JSON)
    with open("hindi_transcription.json", "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    print("✂️ Building chunks...")
    chunks = build_base_chunks(segments)

    # ✅ Save Hindi subtitles (SRT)
    hindi_srt = generate_hindi_srt(chunks)
    with open("hindi.srt", "w", encoding="utf-8") as f:
        f.write(hindi_srt)

    print("🌍 Translating with context awareness...")

    all_translations = []
    prev_context = []

    for batch in batch_chunks_by_time(chunks, max_duration=20):
        texts = [clean_text(c["text"]) for c in batch]

        # Add previous context for better translation
        context_texts = prev_context + texts

        translated = translate_texts(context_texts)

        # Only keep current batch translations
        translated = translated[-len(texts):]

        translated = [fix_translation(t) for t in translated]

        all_translations.extend(translated)

        # Keep last 2 lines as rolling context
        prev_context = texts[-2:]

    print("🧾 Generating English subtitles...")
    srt_output = generate_srt(chunks, all_translations)

    with open("output.srt", "w", encoding="utf-8") as f:
        f.write(srt_output)

    print("✅ Done!")
    print("📄 Files generated:")
    print("   - hindi_transcription.json")
    print("   - hindi.srt")
    print("   - output.srt")


if __name__ == "__main__":
    run_pipeline("input.mp4")