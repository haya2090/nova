# Nova — AI-Powered JARVIS-Style Desktop Assistant

Nova is a Python-based desktop voice assistant inspired by JARVIS. It combines OpenAI-powered conversations, voice recognition, wake-word detection, desktop automation, and a real-time browser-based HUD.

Nova can understand spoken or typed requests, respond using voice, and perform supported system actions through its tool-calling workflow.

## Features

- **AI-powered conversations:** Uses the OpenAI API to understand natural-language requests and generate responses.
- **Voice interaction:** Listen and respond through speech.
- **Wake-word detection:** Activate Nova using "Nova" or "Hey Nova".
- **Clap detection:** Supports clap-based activation.
- **Desktop automation:** Supports application launching, website opening, screenshots, file operations, and system actions.
- **AI tool calling:** Determines when a request requires a supported tool.
- **Real-time HUD:** Displays Nova's current state through a browser-based interface.
- **Chat mode:** Send typed commands through the HUD without using a microphone.
- **Personalized memory:** Stores user preferences, name, and conversation history.
- **Voice responses:** Reads responses aloud.

## Project Structure

```text
Nova/
├── main.py
├── config.py
├── memory.py
├── voice.py
├── wake.py
├── ai.py
├── commands.py
├── automation.py
├── ws_bridge.py
├── requirements.txt
└── gui/
    └── nova_hud.html
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and backend |
| OpenAI API | AI conversations and tool calling |
| Speech Recognition | Voice input and wake-word detection |
| Text-to-Speech | Spoken responses |
| WebSockets | Real-time communication with the HUD |
| HTML, CSS, JavaScript | HUD interface |
| PyAutoGUI | Desktop automation and screenshots |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/haya2090/nova.git
cd nova
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

**Windows installation note:** PyAudio may require additional setup. If installation fails, try:

```bash
pip install pipwin
pipwin install pyaudio
```

PyAutoGUI is optional if you do not need screenshot functionality.

### 3. Configure your OpenAI API key

Set your API key as an environment variable:

```cmd
setx OPENAI_API_KEY "your-api-key"
```

Open a new terminal after setting the variable.

Alternatively, configure the key in `config.py`. Avoid committing API keys or other secrets to GitHub.

### 4. Run Nova

```bash
python main.py
```

### 5. Open the HUD

Open this file in your browser:

```text
gui/nova_hud.html
```

The HUD connects to the Python backend through:

```text
ws://localhost:8765
```

Once connected, the interface displays Nova's live status.

## How It Works

Nova processes voice and typed input through its AI workflow.

1. Wake-word or clap detection activates the assistant.
2. Nova listens for a request or receives typed input.
3. The AI component interprets the request.
4. If an available tool is needed, Nova executes the corresponding action.
5. Nova generates a response and speaks it aloud.
6. The HUD updates to reflect the current state.

## HUD States

The interface supports the following states:

```text
SLEEPING
   ↓
WAKING
   ↓
LISTENING
   ↓
THINKING
   ↓
EXECUTING
   ↓
SPEAKING
   ↓
SLEEPING
```

The `EXECUTING` state appears when Nova calls a tool.

## Supported Commands

Nova's documented capabilities include:

- Opening applications
- Opening websites
- Searching the web
- Getting the current system time
- Getting the current date
- Taking screenshots
- Locking the system
- Answering general questions

Actual availability depends on the implemented tools and local system configuration.

## Chat Mode

Nova also supports text-based interaction through the HUD.

Users can type a request and submit it using Send or Enter. The request follows the same AI processing workflow as spoken input, making it useful when microphone access is unavailable.

## Memory and Personalization

Nova includes a memory module that stores information such as:

- User name
- Preferences
- Conversation history

The assistant can use stored information to provide more personalized interactions.

## Future Improvements

Potential enhancements include:

- Integrating Nova into a native desktop window using PyWebView.
- Improving offline wake-word detection with Porcupine.
- Adding more desktop automation commands.
- Integrating real CPU and RAM monitoring using `psutil`.
- Expanding memory and personalization capabilities.

## Project Goals

This project explores the integration of conversational AI with desktop automation and voice-based interaction.

It demonstrates practical applications of Python, AI APIs, speech recognition, WebSocket communication, and frontend-backend integration.

## Live Demo

[View Nova](https://nova-psi-lyart.vercel.app/)

**Note:** The live website is the deployed HUD/demo interface. Running the full desktop assistant requires the local Python backend and a configured API key.

## Developer

**Shainaz Khan**

- GitHub: https://github.com/haya2090
- Project Repository: https://github.com/haya2090/nova
