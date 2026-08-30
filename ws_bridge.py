"""
Local WebSocket server that pushes Nova's state (and transcript lines) to
the HUD (nova_hud.html) in real time.

Usage from main.py:
    import ws_bridge
    ws_bridge.start()                       # once, at startup
    ws_bridge.push("listening")             # change HUD state
    ws_bridge.push("speaking", text="...", speaker="nova")  # + transcript line

The server runs in a background thread with its own asyncio event loop, so
the rest of Nova (which uses blocking calls like speech_recognition and
pyttsx3) can stay simple, synchronous code.
"""

import asyncio
import json
import threading

import websockets

import config

_clients = set()
_loop = None
_text_handler = None  # function(str) -> None, set via on_user_text()


def on_user_text(fn):
    """
    Register a function to call when the HUD sends typed text (chat mode).
    fn will be called with the plain text string, in its own thread, so it's
    safe for it to do blocking work (call the AI, speak, etc.) without
    freezing the WebSocket server.
    """
    global _text_handler
    _text_handler = fn


async def _handler(websocket):
    _clients.add(websocket)
    try:
        async for raw in websocket:
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                continue

            if msg.get("type") == "user_text" and _text_handler:
                text = (msg.get("text") or "").strip()
                if text:
                    threading.Thread(target=_text_handler, args=(text,), daemon=True).start()
    finally:
        _clients.discard(websocket)


async def _broadcast(message: dict):
    if not _clients:
        return
    data = json.dumps(message)
    await asyncio.gather(*[c.send(data) for c in list(_clients)], return_exceptions=True)


def _run_server():
    global _loop
    _loop = asyncio.new_event_loop()
    asyncio.set_event_loop(_loop)

    async def _main():
        async with websockets.serve(_handler, config.WS_HOST, config.WS_PORT):
            print(f"Nova bridge running at ws://{config.WS_HOST}:{config.WS_PORT}")
            await asyncio.Future()  # run forever

    _loop.run_until_complete(_main())


def start():
    """Call once at program start. Starts the WebSocket server in a background thread."""
    thread = threading.Thread(target=_run_server, daemon=True)
    thread.start()


def push(state: str, text: str = None, speaker: str = None):
    """
    Update the HUD. Safe to call even if no HUD is connected yet (no-ops).
    state:   'sleeping' | 'listening' | 'thinking' | 'speaking'
    text:    optional transcript line to append
    speaker: 'you' or 'nova' (defaults to 'nova' if text is given)
    """
    if _loop is None:
        return
    message = {"state": state}
    if text is not None:
        message["text"] = text
        message["speaker"] = speaker or "nova"
    asyncio.run_coroutine_threadsafe(_broadcast(message), _loop)
