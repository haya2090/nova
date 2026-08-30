"""
Wraps Nova's actions (open apps, open sites, search, time/date, screenshots,
lock screen) as OpenAI tool definitions, so the AI model itself decides when
to call them instead of a separate rule-based text matcher going first.

ai.py imports AVAILABLE_TOOLS (name -> function) and TOOLS_SCHEMA (the JSON
schema OpenAI needs) from here.
"""

import commands
import automation

AVAILABLE_TOOLS = {
    "open_application": commands.open_application,
    "open_website": commands.open_website,
    "search_web": commands.search_web,
    "get_system_time": commands.get_system_time,
    "get_system_date": commands.get_system_date,
    "take_screenshot": automation.take_screenshot,
    "lock_system": automation.lock_system,
}

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Opens a desktop application, e.g. notepad, calculator, paint, vscode.",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "Name of the app to open."}
                },
                "required": ["app_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "open_website",
            "description": "Opens a known website (google, youtube, chatgpt, github) or a given URL.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url_or_site": {"type": "string", "description": "Site name or URL to open."}
                },
                "required": ["url_or_site"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Searches Google or YouTube for a query and opens the results in the browser.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "What to search for."},
                    "engine": {
                        "type": "string",
                        "enum": ["google", "youtube"],
                        "description": "Which search engine to use.",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_time",
            "description": "Gets the current local system time.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_date",
            "description": "Gets today's date.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "take_screenshot",
            "description": "Takes a screenshot of the desktop and saves it locally.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lock_system",
            "description": "Locks the computer screen.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]
