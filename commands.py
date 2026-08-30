"""
Deterministic commands Nova can handle without calling the AI at all
(open apps, open sites, search, time/date). handle(text) is the router
main.py calls first; if it returns handled=False, main.py falls back to ai.ask().
"""

import datetime
import subprocess
import sys
import webbrowser

import automation

KNOWN_APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "command prompt": "cmd.exe",
    "vscode": "code",
    "visual studio code": "code",
}

KNOWN_SITES = {
    "google": "https://www.google.com/",
    "youtube": "https://www.youtube.com/",
    "chatgpt": "https://chatgpt.com/",
    "github": "https://github.com/",
}


def open_application(app_name: str) -> str:
    app_name = (app_name or "").strip()
    if not app_name:
        return "No application name given."
    target = KNOWN_APPS.get(app_name.lower(), app_name)
    try:
        if sys.platform == "win32":
            subprocess.Popen(target, shell=True)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-a", app_name])
        else:
            subprocess.Popen([target], shell=True)
        return f"Opened {app_name}."
    except Exception as e:
        return f"Couldn't open {app_name}: {e}"


def open_website(url_or_site: str) -> str:
    url_or_site = (url_or_site or "").strip()
    if not url_or_site:
        return "No site given."
    site = url_or_site.lower()
    url = KNOWN_SITES.get(site, url_or_site)
    if not url.startswith("http"):
        url = "https://" + url
    webbrowser.open(url)
    return f"Opened {url_or_site}."


def search_web(query: str, engine: str = "google") -> str:
    query = (query or "").strip()
    if not query:
        return "No search query given."
    if engine.lower() == "youtube":
        url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
    else:
        url = "https://www.google.com/search?q=" + query.replace(" ", "+")
    webbrowser.open(url)
    return f"Searching for {query} on {engine}."


def get_system_time() -> str:
    return datetime.datetime.now().strftime("%I:%M %p")


def get_system_date() -> str:
    return datetime.datetime.now().strftime("%A, %d %B %Y")


def handle(text: str):
    """
    Try to match text against a known command pattern.
    Returns (handled: bool, response: str). If handled is False, the caller
    should fall back to ai.ask(text) instead.
    """
    t = text.lower().strip()

    if "what time" in t or t.startswith("time"):
        return True, f"It's {get_system_time()}."

    if "what date" in t or "what day" in t or t.startswith("date"):
        return True, f"Today is {get_system_date()}."

    if t.startswith("take a screenshot") or t.startswith("screenshot"):
        return True, automation.take_screenshot()

    if t.startswith("lock") and ("screen" in t or "computer" in t or "pc" in t):
        return True, automation.lock_system()

    if t.startswith("open "):
        target = t[len("open "):].strip()
        if target in KNOWN_SITES:
            return True, open_website(target)
        if target in KNOWN_APPS:
            return True, open_application(target)
        if "." in target:  # looks like a domain/url
            return True, open_website(target)
        return True, open_application(target)

    if t.startswith("search for ") or t.startswith("google "):
        query = t.split(" ", 1)[1] if t.startswith("google ") else t[len("search for "):]
        return True, search_web(query, engine="google")

    if t.startswith("search youtube for ") or t.startswith("youtube "):
        query = t.split(" ", 1)[1] if t.startswith("youtube ") else t[len("search youtube for "):]
        return True, search_web(query, engine="youtube")

    return False, ""
