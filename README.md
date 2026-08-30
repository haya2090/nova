# Nova — JARVIS-style Desktop Assistant

## Project layout

```
Nova/
├── main.py          Controller loop — start here
├── config.py         API keys, wake words, thresholds
├── memory.py         Persists user name/preferences/history to memory_store.json
├── voice.py           listen() / speak()
├── wake.py             Wake word ("Nova"/"Hey Nova") + clap detection
├── ai.py                 OpenAI chat wrapper, uses memory for context
├── commands.py        Deterministic commands (open apps, sites, search, time/date)
├── automation.py    Screenshots, file open/search, lock/shutdown
├── ws_bridge.py       WebSocket server that pushes state to the HUD
├── requirements.txt
└── gui/
    └── nova_hud.html   The HUD — open this in a browser
```

## 1. Install dependencies

```powershell
pip install -r requirements.txt
```

Notes:
- **pyaudio** is the most likely install failure on Windows. If `pip install pyaudio` fails, install a prebuilt wheel instead:
  ```powershell
  pip install pipwin
  pipwin install pyaudio
  ```
- **pyautogui** is only needed for screenshots — safe to skip if you don't need that command, `automation.py` degrades gracefully without it.

## 2. Add your OpenAI API key

Either edit `config.py` directly:
```python
OPENAI_API_KEY = "sk-..."
```
or set it as an environment variable before running (safer — keeps the key out of the file):
```powershell
setx OPENAI_API_KEY "sk-..."
```
(then open a new terminal so it takes effect).

## 3. Calibrate clap detection (optional but recommended)

Clap thresholds vary a lot by microphone. Run:
```powershell
python wake.py
```
Clap near your mic and watch the printed volume numbers. Set `CLAP_THRESHOLD` in `config.py` to a value comfortably above your room noise but below a clap's peak.

## 4. Run Nova

```powershell
python main.py
```

Then open `gui/nova_hud.html` in your browser (double-click it, or drag it into a browser window). It will show "CONNECTING TO NOVA BACKEND…" briefly, then switch to "CONNECTED" once it links up to `main.py` over `ws://localhost:8765`.

Say **"Nova"** or **"Hey Nova"**, or clap, and the HUD should animate through `LISTENING → THINKING → SPEAKING` in real time as you talk to it.

## 5. How Nova decides what to do

Every message goes to GPT (`ai.py`), along with a list of tools it can call:
`open_application`, `open_website`, `search_web`, `get_system_time`,
`get_system_date`, `take_screenshot`, `lock_system` (all defined in `tools.py`,
implemented in `commands.py`/`automation.py`).

GPT itself decides — from the wording of what you said — whether to just
answer in words, or call one of those tools first and then answer using the
result. There's no separate rule-based command matcher anymore; this is a
single, smarter brain. Ask "what time is it," and GPT calls `get_system_time`
itself; ask "what's the capital of France," and it just answers directly.

Trade-off worth knowing: every message now costs an API call, even for
simple ones like checking the time — there's no free/instant deterministic
shortcut anymore. In exchange, phrasing is much more flexible ("can you
possibly open notepad for me" works exactly as well as "open notepad").

## 6. The HUD's states

`SLEEPING → WAKING → LISTENING → THINKING → EXECUTING (if a tool is used) → SPEAKING → SLEEPING`

`WAKING` fires the moment a wake word/clap is detected — a brief flash
before Nova starts listening. `EXECUTING` fires only when `ai.py` actually
calls a tool (it's pushed from inside `ai.py`, not guessed from `main.py`),
showing which action is running, e.g. "open application".

## 7. Chat mode (type instead of speak)

The HUD has a text box at the bottom — type a command and hit Send/Enter,
and it's sent to Python over the same WebSocket, processed exactly like a
spoken command would be (goes through `ai.py`, can trigger tools, gets
spoken back via `voice.speak()`). Useful for testing without a mic, or as
an alternate input method. The "CHAT MODE / VOICE MODE" button next to it
is just a label toggle — voice input keeps working from the Python side
regardless of what it says.

The CPU/RAM numbers in the side panel are cosmetic placeholders (a browser
can't read real OS stats) — see the comment in `nova_hud.html` for how to
wire in real numbers via `psutil` if you want that later.

## 6. Next steps to extend it

- **Embed the HUD in a native window** instead of a browser tab: use `pywebview` pointed at `gui/nova_hud.html` — no code changes needed on the HUD side, it already just needs a WebSocket connection.
- **Add more commands**: extend `commands.handle()` in `commands.py` — it's a simple text-match dispatcher, easy to add new `if t.startswith(...)` branches.
- **Give Nova a name for you**: call `memory.set_user_name("...")` — `main.py` already greets you by name if it's set.
- **Swap the wake word engine**: `wake.listen_for_wake_word()` currently uses full Google speech recognition per poll, which is simple but has API latency. For instant offline wake detection, look at `Porcupine` (Picovoice) as a drop-in replacement for that one function.
