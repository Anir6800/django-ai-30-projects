"""Checks an uploaded audio file."""

# Gemini accepts requests up to 20 MB, and audio grows by one third when we send it.
MAX_AUDIO_SIZE = 14 * 1024 * 1024


def audio_type(name, start):
    """Looks at the file name and at the first bytes. Returns the type or None."""
    name = name.lower()
    if name.endswith(".wav") and start[:4] == b"RIFF" and start[8:12] == b"WAVE":
        return "audio/wav"
    is_mp3 = start[:3] == b"ID3" or (len(start) > 1 and start[0] == 0xFF and start[1] >= 0xE0)
    if name.endswith(".mp3") and is_mp3:
        return "audio/mp3"
    return None


def check_audio(file):
    """Returns an error message, or an empty text when the file is fine."""
    if file.size > MAX_AUDIO_SIZE:
        return "The file is bigger than 14 MB."
    start = file.read(12)
    file.seek(0)  # go back to the start so Django can save the full file
    if not audio_type(file.name, start):
        return "Please upload a real MP3 or WAV file."
    return ""
