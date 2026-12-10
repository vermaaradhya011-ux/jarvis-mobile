import os
import re
import json
import time
import difflib
import subprocess
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-2.5-flash"  # change if Google renames it
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"
WAKE_WORD = "jarvis"
MEMORY_FILE = os.path.expanduser("~/jarvis_memory.json")

APPS = {
    "youtube": "com.google.android.youtube",
    "whatsapp": "com.whatsapp",
    "chrome": "com.android.chrome",
    "maps": "com.google.android.apps.maps",
    "spotify": "com.spotify.music",
    "gmail": "com.google.android.gm",
    "instagram": "com.instagram.android",
    "telegram": "org.telegram.messenger",
    "settings": "com.android.settings",
    "play store": "com.android.vending",
    "photos": "com.google.android.apps.photos",
    "camera": None,  # handled with an intent
}

history = []


# ---------- helpers ----------
def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()


def speak(text):
    print("Jarvis:", text)
    subprocess.run(["termux-tts-speak", text])


def listen():
    return run(["termux-speech-to-text"])


# ---------- memory ----------
def load_memory():
    try:
        with open(MEMORY_FILE) as f:
            return json.load(f)
    except Exception:
        return []


def save_memory(facts):
    with open(MEMORY_FILE, "w") as f:
        json.dump(facts, f, indent=2)


def system_prompt():
    facts = load_memory()
    mem = "\n".join(f"- {x}" for x in facts) if facts else "(nothing yet)"
    return (
        "You are Jarvis, a witty, concise voice assistant on an Android phone. "
        "Keep replies under 3 sentences. No markdown, no emojis, no lists. "
        f"Facts you know about the user:\n{mem}"
    )


# ---------- LLM ----------
def ask_llm(user_text):
    history.append({"role": "user", "parts": [{"text": user_text}]})
    body = {
        "system_instruction": {"parts": [{"text": system_prompt()}]},
        "contents": history[-20:],
        "tools": [{"google_search": {}}],  # live web info
    }
    try:
        r = requests.post(URL, json=body, timeout=40)
        parts = r.json()["candidates"][0]["content"]["parts"]
        reply = " ".join(p.get("text", "") for p in parts).strip()
    except Exception:
        reply = "Sorry, I couldn't reach my brain."
    history.append({"role": "model", "parts": [{"text": reply}]})
    return reply


# ---------- contacts, calls, SMS ----------
def find_contact(name):
    try:
        contacts = json.loads(run(["termux-contact-list"]))
    except Exception:
        return None
    names = {c["name"].lower(): c["number"] for c in contacts if c.get("name") and c.get("number")}
    match = difflib.get_close_matches(name.lower().strip(), names.keys(), n=1, cutoff=0.5)
    return (match[0], names[match[0]]) if match else None


def do_call(name):
    c = find_contact(name)
    if not c:
        return f"I couldn't find {name} in your contacts."
    subprocess.run(["termux-telephony-call", c[1]])
    return f"Calling {c[0]}."


def do_sms(name, message):
    c = find_contact(name)
    if not c:
        return f"I couldn't find {name} in your contacts."
    speak(f"Send to {c[0]}: {message}. Say yes to confirm.")
    if "yes" in listen().lower():
        subprocess.run(["termux-sms-send", "-n", c[1], message])
        return "Message sent."
    return "Cancelled."


# ---------- timers and alarms ----------
UNITS = {"second": 1, "minute": 60, "hour": 3600}


def set_timer(amount, unit):
    seconds = int(amount) * UNITS[unit]
    subprocess.run([
        "am", "start", "-a", "android.intent.action.SET_TIMER",
        "--ei", "android.intent.extra.alarm.LENGTH", str(seconds),
        "--ez", "android.intent.extra.alarm.SKIP_UI", "true",
    ], capture_output=True)
    return f"Timer set for {amount} {unit}{'s' if int(amount) != 1 else ''}."


def set_alarm(hour, minute):
    subprocess.run([
        "am", "start", "-a", "android.intent.action.SET_ALARM",
        "--ei", "android.intent.extra.alarm.HOUR", str(hour),
        "--ei", "android.intent.extra.alarm.MINUTES", str(minute),
        "--ez", "android.intent.extra.alarm.SKIP_UI", "true",
    ], capture_output=True)
    return f"Alarm set for {hour}:{minute:02d}."


# ---------- apps ----------
def open_app(name):
    name = name.lower().strip()
    if name == "camera":
        subprocess.run(["am", "start", "-a", "android.media.action.IMAGE_CAPTURE"], capture_output=True)
        return "Opening camera."
    pkg = APPS.get(name)
    if pkg:
        subprocess.run(["monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1"], capture_output=True)
        return f"Opening {name}."
    subprocess.run(["termux-open-url", f"https://www.google.com/search?q={name}"])
    return f"I don't know that app, so I searched for {name}."


# ---------- command router ----------
def handle_action(text):
    t = text.lower().strip()

    # memory
    m = re.match(r"remember (that )?(.+)", t)
    if m:
        facts = load_memory()
        facts.append(m.group(2))
        save_memory(facts)
        return "Got it, I'll remember that."
    if "forget everything" in t:
        save_memory([])
        return "Memory cleared."
    if "what do you remember" in t or "what do you know about me" in t:
        facts = load_memory()
        return "; ".join(facts) if facts else "I don't know anything about you yet."

    # timers and alarms
    m = re.search(r"timer (for )?(\d+) (second|minute|hour)", t)
    if m:
        return set_timer(m.group(2), m.group(3))
    m = re.search(r"alarm (for|at) (\d{1,2})(?::(\d{2}))? ?(am|pm)?", t)
    if m:
        h, mi, ap = int(m.group(2)), int(m.group(3) or 0), m.group(4)
        if ap == "pm" and h < 12:
            h += 12
        if ap == "am" and h == 12:
            h = 0
        return set_alarm(h, mi)

    # calls and texts
    m = re.match(r"(text|message|sms) (.+?) (saying|that says|and say) (.+)", t)
    if m:
        return do_sms(m.group(2), m.group(4))
    m = re.match(r"(call|phone|ring) (.+)", t)
    if m:
        return do_call(m.group(2))

    # device
    if "battery" in t:
        info = json.loads(run(["termux-battery-status"]))
        return f"Battery is at {info['percentage']} percent."
    if "torch on" in t or "flashlight on" in t:
        run(["termux-torch", "on"])
        return "Torch on."
    if "torch off" in t or "flashlight off" in t:
        run(["termux-torch", "off"])
        return "Torch off."
    m = re.search(r"volume (up|down)", t)
    if m:
        run(["termux-volume", "music", "12" if m.group(1) == "up" else "4"])
        return f"Volume {m.group(1)}."
    if t.startswith("open "):
        return open_app(t[5:])
    m = re.match(r"(?:search|google) (?:for )?(.+)", t)
    if m:
        subprocess.run(["termux-open-url", f"https://www.google.com/search?q={m.group(1)}"])
        return "Searching."

    return None


# ---------- main loop ----------
def process(text):
    return handle_action(text) or ask_llm(text)


def main():
    if not API_KEY:
        print("Set your key first: export GEMINI_API_KEY='your_key'")
        return
    subprocess.run(["termux-wake-lock"])
    speak("Jarvis online. Say my name when you need me.")
    active = False
    misses = 0
    while True:
        text = listen()
        if not text:
            misses += 1
            if active and misses >= 2:
                active = False  # back to sleep
            time.sleep(0.5)
            continue
        misses = 0
        low = text.lower()
        print("Heard:", text)

        if not active:
            if WAKE_WORD not in low:
                continue
            command = low.split(WAKE_WORD, 1)[1].strip(" ,.!?")
            active = True
            if not command:
                speak("Yes?")
                continue
            text = command
            low = command

        if any(w in low for w in ["goodbye", "shut down", "exit"]):
            speak("Goodbye.")
            run(["termux-wake-unlock"])
            break
        if any(w in low for w in ["that's all", "thats all", "go to sleep"]):
            speak("Standing by.")
            active = False
            continue

        speak(process(text))


if __name__ == "__main__":
    main()
