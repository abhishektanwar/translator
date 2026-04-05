import whisper

model = whisper.load_model("large")


def transcribe(audio_path):
    result = model.transcribe(
        audio_path,
        language="hi",
        task="transcribe",

        word_timestamps=True,

        # ⚠️ IMPORTANT: remove aggressive filters for now
        temperature=0.0,
        beam_size=5,

        condition_on_previous_text=True
    )

    # 🔥 DEBUG: check if words exist
    for seg in result["segments"]:
        print("WORDS PRESENT:", "words" in seg)

    return result["segments"]