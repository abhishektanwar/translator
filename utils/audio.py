import subprocess

def extract_audio(video_path, audio_path="audio.wav"):
    subprocess.run([
        "ffmpeg", "-i", video_path,
        "-ac", "1", "-ar", "16000",
        "-vn", audio_path
    ], check=True)