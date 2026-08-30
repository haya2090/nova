"""
Voice I/O for Nova.

speak(text)  -> speaks text aloud (offline TTS via pyttsx3) and prints it.
listen()     -> records from the default mic and returns recognized text,
                or None if nothing was understood / no speech was detected.
"""

from typing import Optional

import speech_recognition as sr
import pyttsx3

import config

_recognizer = sr.Recognizer()
_engine = pyttsx3.init()
_engine.setProperty("rate", config.TTS_RATE)

_voices = _engine.getProperty("voices")
if _voices and 0 <= config.TTS_VOICE_INDEX < len(_voices):
    _engine.setProperty("voice", _voices[config.TTS_VOICE_INDEX].id)


def speak(text: str) -> None:
    """Speak text out loud and print it to the console."""
    print(f"Nova: {text}")
    _engine.say(text)
    _engine.runAndWait()


def listen(timeout: Optional[int] = None, phrase_time_limit: Optional[int] = None) -> Optional[str]:
    """
    Listen from the default microphone for a single phrase and return the
    recognized text, or None if nothing was captured/understood.
    """
    timeout = timeout or config.LISTEN_TIMEOUT
    phrase_time_limit = phrase_time_limit or config.PHRASE_TIME_LIMIT

    with sr.Microphone() as source:
        _recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = _recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            return None

    try:
        text = _recognizer.recognize_google(audio)  # type: ignore[attr-defined]
        return text
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print(f"Speech API error: {e}")
        return None


if __name__ == "__main__":
    # Quick manual test: python voice.py
    speak("Voice module online. Say something.")
    heard = listen()
    print("Heard:", heard)
