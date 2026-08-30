"""
Nova — main controller.

Loop:
  sleeping -> (wake word or clap) -> listening -> (speech captured)
           -> thinking (command match or AI call) -> speaking -> sleeping

Run with:  python main.py
Open gui/nova_hud.html in a browser (or via pywebview) to see the HUD
react live to each state.
"""

import time

import ai
import memory
import voice
import wake
import ws_bridge


def handle_user_text(text: str) -> str:
    """Send text straight to the AI brain — it decides whether to just reply
    or call a tool (open app, search, time/date, etc.) first. Returns the reply."""
    ws_bridge.push("thinking")
    return ai.ask(text)  # ai.ask() records history itself; pushes "executing" if it uses a tool


def handle_typed_text(text: str):
    """Called by ws_bridge when the HUD sends a typed (chat mode) message."""
    ws_bridge.push("listening", text=text, speaker="you")
    reply = handle_user_text(text)
    ws_bridge.push("speaking", text=reply, speaker="nova")
    voice.speak(reply)
    ws_bridge.push("sleeping")


def main():
    print("Nova starting...")
    ws_bridge.start()
    ws_bridge.on_user_text(handle_typed_text)  # lets the HUD's chat box talk to Nova too
    time.sleep(1)  # give the WebSocket server a moment to come up
    ws_bridge.push("sleeping")

    name = memory.get_user_name()
    greeting = f"Nova online. Welcome back, {name}." if name else "Nova online."
    voice.speak(greeting)

    print("Say 'Nova' or 'Hey Nova', or clap, to wake her. Ctrl+C to quit.")

    while True:
        try:
            woke = wake.listen_for_wake_word(poll_seconds=3) or wake.wait_for_clap(
                timeout=0.5
            )
            if not woke:
                continue

            ws_bridge.push("waking")
            ws_bridge.push("listening")
            voice.speak("Yes, I'm listening.")

            command_text = voice.listen()
            if not command_text:
                ws_bridge.push("sleeping")
                continue

            ws_bridge.push("listening", text=command_text, speaker="you")

            reply = handle_user_text(command_text)

            ws_bridge.push("speaking", text=reply, speaker="nova")
            voice.speak(reply)

            ws_bridge.push("sleeping")

        except KeyboardInterrupt:
            print("\nNova shutting down.")
            break
        except Exception as e:
            print(f"Unexpected error: {e}")
            ws_bridge.push("sleeping")


if __name__ == "__main__":
    main()
