"""Voice tools: read aloud (gTTS), listen (SpeechRecognition), and hum (NumPy)."""
import io
import re
import wave

import numpy as np

# language name -> (gTTS code, speech-to-text code)
LANGUAGES = {
    "Malayalam": ("ml", "ml-IN"),
    "Hindi": ("hi", "hi-IN"),
    "Tamil": ("ta", "ta-IN"),
    "Telugu": ("te", "te-IN"),
    "Kannada": ("kn", "kn-IN"),
    "English": ("en", "en-IN"),
}


def text_to_speech(text: str, language: str) -> bytes:
    """Return MP3 bytes that say `text` aloud. Needs internet."""
    from gtts import gTTS

    buf = io.BytesIO()
    gTTS(text=text[:1500], lang=LANGUAGES[language][0]).write_to_fp(buf)
    return buf.getvalue()


def speech_to_text(wav_bytes: bytes, language: str) -> str:
    """Turn a recorded WAV answer into text. Needs internet."""
    import speech_recognition as sr

    recognizer = sr.Recognizer()
    with sr.AudioFile(io.BytesIO(wav_bytes)) as source:
        audio = recognizer.record(source)
    return recognizer.recognize_google(audio, language=LANGUAGES[language][1])


# ---------- humming ----------
_NOTE_RE = re.compile(r"^([A-G])(#?)([3-5])$")
_SEMITONES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
DEFAULT_TUNE = [["C4", 1], ["D4", 1], ["E4", 1], ["C4", 1], ["E4", 1], ["D4", 1], ["C4", 2]]


def _freq(note: str):
    m = _NOTE_RE.match(note.strip())
    if not m:
        return None
    name, sharp, octave = m.groups()
    semis = _SEMITONES[name] + (1 if sharp else 0) + (int(octave) - 4) * 12
    return 261.63 * (2 ** (semis / 12))  # C4 = 261.63 Hz


def clean_tune(tune) -> list:
    """Keep only valid [note, beats] pairs; fall back to a default tune."""
    out = []
    for item in (tune or [])[:16]:
        try:
            note, beats = item
            if _freq(str(note)) and 0.25 <= float(beats) <= 4:
                out.append([str(note).strip(), float(beats)])
        except Exception:
            continue
    return out or DEFAULT_TUNE


def hum_wav(tune, bpm: int = 100) -> bytes:
    """Make a soft 'hum' (sine wave with a gentle fade) and return WAV bytes."""
    rate = 22050
    beat = 60 / bpm
    chunks = []
    for note, beats in clean_tune(tune):
        n = int(rate * beat * beats)
        t = np.linspace(0, beat * beats, n, endpoint=False)
        wave_ = np.sin(2 * np.pi * _freq(note) * t) + 0.3 * np.sin(2 * np.pi * 2 * _freq(note) * t)
        fade = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (0.05 * rate))
        chunks.append(wave_ * fade * 0.35)
        chunks.append(np.zeros(int(rate * 0.04)))
    samples = (np.concatenate(chunks) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


def vibration_pattern(tune, bpm: int = 100) -> list:
    """Milliseconds [buzz, pause, buzz, ...] so deaf learners can FEEL the beat."""
    beat_ms = 60000 / bpm
    pattern = []
    for _, beats in clean_tune(tune):
        pattern += [int(beat_ms * beats * 0.8), int(beat_ms * beats * 0.2) + 40]
    return pattern
