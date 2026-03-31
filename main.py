from utils.audio import extract_audio
from utils.transcription import transcribe
from utils.chunking import build_base_chunks, batch_chunks
from utils.translation import translate_texts
from utils.srt_gen import generate_srt
from utils.text_utils import clean_text, fix_translation


def run_pipeline(video_path):
    print("🎬 Extracting audio...")
    extract_audio(video_path)

    print("🗣️ Transcribing...")
    segments = transcribe("audio.wav")

    print("✂️ Building chunks...")
    chunks = build_base_chunks(segments)

    print("🌍 Translating in batches...")

    all_translations = []

    for batch in batch_chunks(chunks, batch_size=4):
        texts = [clean_text(c["text"]) for c in batch]

        translated = translate_texts(texts)

        # Apply idiom fixes
        translated = [fix_translation(t) for t in translated]

        all_translations.extend(translated)

    print("🧾 Generating subtitles...")
    srt_output = generate_srt(chunks, all_translations)

    with open("output.srt", "w") as f:
        f.write(srt_output)

    print("✅ Done! Saved as output.srt")


if __name__ == "__main__":
    run_pipeline("input.mp4")