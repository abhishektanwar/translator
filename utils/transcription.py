import whisper

model = whisper.load_model("large")  # use "large" if your Mac can handle

def transcribe(audio_path):
    result = model.transcribe(
        audio_path,
        word_timestamps=True,
        language="hi"
    )
    return result["segments"]