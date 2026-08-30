"""
Nova's AI brain — tool-calling version.

Every user message goes to GPT along with a list of available tools
(open apps, open sites, search, time/date, screenshot, lock). GPT itself
decides whether to just answer in words, or call one or more tools first
and then answer using the result. This replaces the simpler "commands.py
checks first, AI is just a fallback" approach with a single, smarter brain.
"""

import json

from openai import OpenAI

import config
import memory
import ws_bridge
from tools import AVAILABLE_TOOLS, TOOLS_SCHEMA

_client = OpenAI(api_key=config.OPENAI_API_KEY)


def _run_tool(name, args):
    if name in AVAILABLE_TOOLS:
        try:
            return AVAILABLE_TOOLS[name](**args)
        except Exception as e:
            return f"Tool error: {e}"
    return "Error: tool not found."


def ask(user_text: str) -> str:
    """
    Send user_text to GPT along with recent history and the available tools.
    GPT may call one or more tools; we execute them and send the results
    back so it can produce a final natural-language reply. Returns that reply.
    """
    messages = [{"role": "system", "content": config.AI_SYSTEM_PROMPT}]
    messages += memory.get_conversation_for_ai(n=10)
    messages.append({"role": "user", "content": user_text})

    try:
        response = _client.chat.completions.create(
            model=config.AI_MODEL,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
            temperature=0.6,
            max_tokens=250,
        )
        message = response.choices[0].message

        if message.tool_calls:
            messages.append(message)

            for call in message.tool_calls:
                fn_name = call.function.name
                fn_args = json.loads(call.function.arguments or "{}")

                print(f"[Nova is using tool]: {fn_name}({fn_args})")
                ws_bridge.push("executing", text=f"{fn_name.replace('_', ' ')}", speaker="nova")

                result = _run_tool(fn_name, fn_args)

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "name": fn_name,
                        "content": str(result),
                    }
                )

            follow_up = _client.chat.completions.create(
                model=config.AI_MODEL,
                messages=messages,
                temperature=0.6,
                max_tokens=250,
            )
            reply = follow_up.choices[0].message.content.strip()
        else:
            reply = (message.content or "").strip()

    except Exception as e:
        reply = f"I couldn't reach the AI service right now: {e}"

    memory.add_to_history("user", user_text)
    memory.add_to_history("nova", reply)
    return reply


if __name__ == "__main__":
    # Quick manual test: python ai.py
    while True:
        q = input("You: ")
        if q.lower() in ("quit", "exit"):
            break
        print("Nova:", ask(q))
