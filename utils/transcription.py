import whisper

model = whisper.load_model("large")  # you can switch to "medium" if slow


def transcribe(audio_path):
    result = model.transcribe(
        audio_path,
        word_timestamps=True,
        language="hi",
        condition_on_previous_text=True
    )
    return result["segments"]