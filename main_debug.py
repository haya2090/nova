"""
Nova — DEBUG MODE main controller.

This is a simplified version of main.py that skips wake word and clap
detection entirely. Instead: press Enter, then speak. This exists purely
to prove the rest of the pipeline (mic -> speech-to-text -> commands/AI ->
text-to-speech -> HUD) works, without the added complexity of wake-word
timing and mic sensitivity tuning.

Once this works end-to-end, switch back to main.py for real wake-word
behavior.

Run with:  python main_debug.py
"""

import time

import ai
import voice
import ws_bridge


def handle_user_text(text: str) -> str:
    ws_bridge.push("thinking")
    return ai.ask(text)


def handle_typed_text(text: str):
    """Called by ws_bridge when the HUD's chat box sends text — lets you test
    Nova entirely from the browser, no mic needed."""
    ws_bridge.push("listening", text=text, speaker="you")
    reply = handle_user_text(text)
    print(f">>> [chat] Reply: {reply}")
    ws_bridge.push("speaking", text=reply, speaker="nova")
    voice.speak(reply)
    ws_bridge.push("sleeping")


def main():
    print("Nova (DEBUG MODE) starting...")
    ws_bridge.start()
    ws_bridge.on_user_text(handle_typed_text)
    time.sleep(1)
    ws_bridge.push("sleeping")

    voice.speak("Nova debug mode online.")
    print("\nPress ENTER, then speak your command. Type 'quit' + Enter to exit.\n")

    while True:
        typed = input("Press ENTER to talk (or type 'quit'): ").strip().lower()
        if typed == "quit":
            print("Nova shutting down.")
            break

        ws_bridge.push("listening")
        print("Listening... speak now.")
        voice.speak("Listening.")

        command_text = voice.listen()

        if not command_text:
            print(">>> Got nothing back from voice.listen(). Either silence, or recognition failed.")
            ws_bridge.push("sleeping")
            continue

        print(f">>> Heard: {command_text}")
        ws_bridge.push("listening", text=command_text, speaker="you")

        reply = handle_user_text(command_text)
        print(f">>> Reply: {reply}")

        ws_bridge.push("speaking", text=reply, speaker="nova")
        voice.speak(reply)

        ws_bridge.push("sleeping")


if __name__ == "__main__":
    main()
