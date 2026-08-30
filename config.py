"""
Central configuration for Nova.
Fill in OPENAI_API_KEY below, or set it as an environment variable instead
(recommended so you don't accidentally commit your key to git).
"""

import os

# ---- API Keys ----
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY_HERE")

# ---- Wake Settings ----
WAKE_WORDS = ["nova", "hey nova"]
CLAP_ENABLED = True
# Amplitude threshold for a clap, roughly 0.0-1.0 (RMS of the raw mic signal).
# This is VERY mic-dependent. Run `python wake.py` directly to print live
# volume levels and tune this number until claps clearly cross the threshold
# but normal room noise/talking doesn't.
CLAP_THRESHOLD = 0.02
CLAP_LOOP_TIMEOUT = 0.5  # seconds per clap-check poll in the main loop

# ---- Voice Settings ----
TTS_RATE = 175
TTS_VOICE_INDEX = 0        # index into pyttsx3 voices list; try 1 for a different voice
LISTEN_TIMEOUT = 5         # seconds to wait for speech to start before giving up
PHRASE_TIME_LIMIT = 8      # max seconds for a single spoken command

# ---- WebSocket Bridge (Python <-> HUD) ----
WS_HOST = "localhost"
WS_PORT = 8765

# ---- Memory ----
MEMORY_FILE = "memory_store.json"

# ---- AI ----
AI_MODEL = "gpt-4o-mini"
AI_SYSTEM_PROMPT = (
    "You are Nova, a helpful, concise voice assistant running on the user's "
    "desktop. Keep answers short and conversational since they will be read "
    "aloud by a text-to-speech engine. Avoid markdown, bullet points, or long "
    "lists in your replies."
)
