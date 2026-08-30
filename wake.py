"""
Wake system for Nova: listens for the wake word ("Nova" / "Hey Nova") or a
clap, so the rest of the pipeline only fires when actually addressed.
"""

import time

import numpy as np
import sounddevice as sd
import speech_recognition as sr

import config

_recognizer = sr.Recognizer()


def listen_for_wake_word(poll_seconds: int = 3) -> bool:
    """
    Listen briefly on the mic and return True if a wake word was heard.
    Meant to be called repeatedly in a loop from main.py — each call blocks
    for at most ~poll_seconds.
    """
    with sr.Microphone() as source:
        try:
            audio = _recognizer.listen(source, timeout=poll_seconds, phrase_time_limit=poll_seconds)
        except sr.WaitTimeoutError:
            return False

    try:
        text = _recognizer.recognize_google(audio).lower()  # type: ignore[attr-defined]
    except (sr.UnknownValueError, sr.RequestError):
        return False

    return any(w in text for w in config.WAKE_WORDS)


def wait_for_clap(timeout: float = 0.5) -> bool:
    """
    Briefly samples the mic for a loud, short amplitude spike (a clap).
    Cheap to poll often since it doesn't run speech recognition.
    Returns True if a clap-like peak was detected within `timeout` seconds.
    """
    if not config.CLAP_ENABLED:
        return False

    detected = {"clap": False}

    def callback(indata, frames, time_info, status):
        volume = float(np.linalg.norm(indata)) / len(indata)
        if volume > config.CLAP_THRESHOLD:
            detected["clap"] = True

    try:
        with sd.InputStream(callback=callback, channels=1, samplerate=44100):
            start = time.time()
            while not detected["clap"]:
                if (time.time() - start) > timeout:
                    return False
                time.sleep(0.02)
    except Exception as e:
        print(f"Clap detection unavailable: {e}")
        return False

    return True


if __name__ == "__main__":
    # Calibration helper: python wake.py
    # Prints live mic volume so you can tune config.CLAP_THRESHOLD.
    print("Listening for volume levels. Clap and watch the numbers. Ctrl+C to stop.")

    def callback(indata, frames, time_info, status):
        volume = float(np.linalg.norm(indata)) / len(indata)
        bar = "#" * int(volume * 500)
        print(f"{volume:.4f} {bar}")

    with sd.InputStream(callback=callback, channels=1, samplerate=44100):
        while True:
            time.sleep(0.1)
