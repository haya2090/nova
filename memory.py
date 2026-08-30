"""
Simple JSON-backed memory for Nova: user name, preferences, and recent
conversation history (used to give the AI brain short-term context).
"""

import json
import os
from datetime import datetime

import config

DEFAULT_MEMORY = {
    "user_name": None,
    "preferences": {},
    "history": [],  # list of {"role": "user"/"nova", "text": ..., "time": ...}
}


def _load():
    if not os.path.exists(config.MEMORY_FILE):
        return dict(DEFAULT_MEMORY)
    try:
        with open(config.MEMORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # backfill any missing keys from DEFAULT_MEMORY
            for k, v in DEFAULT_MEMORY.items():
                data.setdefault(k, v)
            return data
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_MEMORY)


def _save(data):
    with open(config.MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_user_name():
    return _load().get("user_name")


def set_user_name(name):
    data = _load()
    data["user_name"] = name
    _save(data)


def get_preference(key, default=None):
    return _load().get("preferences", {}).get(key, default)


def set_preference(key, value):
    data = _load()
    data.setdefault("preferences", {})[key] = value
    _save(data)


def add_to_history(role, text, keep_last=50):
    data = _load()
    data.setdefault("history", []).append(
        {
            "role": role,  # "user" or "nova"
            "text": text,
            "time": datetime.now().isoformat(timespec="seconds"),
        }
    )
    data["history"] = data["history"][-keep_last:]
    _save(data)


def get_recent_history(n=10):
    return _load().get("history", [])[-n:]


def get_conversation_for_ai(n=10):
    """Recent history formatted for the OpenAI chat 'messages' array."""
    msgs = []
    for item in get_recent_history(n):
        role = "user" if item["role"] == "user" else "assistant"
        msgs.append({"role": role, "content": item["text"]})
    return msgs
