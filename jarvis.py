import os
import subprocess
import json
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-2.5-flash"  # change if Google renames it
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

SYSTEM = (
    "You are Jarvis, a witty, concise voice assistant on an Android phone. "
    "Keep replies under 3 sentences. No markdown, no emojis."
)

history = []


def speak(text):
    print("Jarvis:", text)
    subprocess.run(["termux-tts-speak", text])


def listen():
    out = subprocess.run(["termux-speech-to-text"], capture_output=True, text=True)
    return out.stdout.strip()


def ask_llm(user_text):
    history.append({"role": "user", "parts": [{"text": user_text}]})
    body = {
        "system_instruction": {"parts": [{"text": SYSTEM}]},
        "contents": history[-20:],
    }
    r = requests.post(URL, json=body, timeout=30)
    try:
        reply = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        reply = "Sorry, I couldn't reach my brain."
    history.append({"role": "model", "parts": [{"text": reply}]})
    return reply


def handle_action(text):
    """Local actions. Return a reply string, or None to fall through to the LLM."""
    t = text.lower()
    if "battery" in t:
        info = json.loads(subprocess.run(["termux-battery-status"], capture_output=True, text=True).stdout)
        return f"Battery is at {info['percentage']} percent."
    if "torch on" in t or "flashlight on" in t:
        subprocess.run(["termux-torch", "on"])
        return "Torch on."
    if "torch off" in t or "flashlight off" in t:
        subprocess.run(["termux-torch", "off"])
        return "Torch off."
    if t.startswith("open "):
        app = t.replace("open ", "", 1).strip()
        # Opens a web search for the app; replace with package names for direct launch
        subprocess.run(["termux-open-url", f"https://www.google.com/search?q={app}"])
        return f"Opening {app}."
    return None


def main():
    if not API_KEY:
        print("Set your key first: export GEMINI_API_KEY='your_key'")
        return
    speak("Jarvis online. How can I help?")
    while True:
        text = listen()
        if not text:
            continue
        print("You:", text)
        if any(w in text.lower() for w in ["goodbye", "exit", "shut down"]):
            speak("Goodbye.")
            break
        reply = handle_action(text) or ask_llm(text)
        speak(reply)


if __name__ == "__main__":
    main()
