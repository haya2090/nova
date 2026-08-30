"""
System automation helpers: screenshots, opening/searching files, and
lock/shutdown commands. Kept separate from commands.py so command routing
logic and OS-level actions don't get tangled together.
"""

import datetime
import os
import subprocess
import sys

try:
    import pyautogui
except ImportError:
    pyautogui = None


def take_screenshot(save_dir: str = "screenshots") -> str:
    if pyautogui is None:
        return "Screenshot tool not installed. Run: pip install pyautogui"
    os.makedirs(save_dir, exist_ok=True)
    filename = os.path.join(
        save_dir, f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    )
    img = pyautogui.screenshot()
    img.save(filename)
    return f"Screenshot saved to {filename}."


def open_file(path: str) -> str:
    path = (path or "").strip()
    if not path or not os.path.exists(path):
        return f"Couldn't find {path}."
    try:
        if sys.platform == "win32":
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
        return f"Opened {path}."
    except Exception as e:
        return f"Couldn't open {path}: {e}"


def search_files(keyword: str, root: str = ".", max_results: int = 10):
    keyword = (keyword or "").lower().strip()
    if not keyword:
        return []
    matches = []
    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            if keyword in name.lower():
                matches.append(os.path.join(dirpath, name))
                if len(matches) >= max_results:
                    return matches
    return matches


def lock_system() -> str:
    if sys.platform == "win32":
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "Locking the screen."
    return "Screen lock isn't wired up for this OS yet."


def shutdown_system(delay_seconds: int = 5) -> str:
    if sys.platform == "win32":
        os.system(f"shutdown /s /t {delay_seconds}")
    else:
        os.system("shutdown -h now")
    return "Shutting down."
