"""Hey Jarvis: wake from the home screen, show the live HUD, then return home.

Needs jarvis2.py and jarvis_hud.html in the same folder.
"""
import os
import json
import time
import threading
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer

import jarvis2

PORT = 8765
HERE = os.path.dirname(os.path.abspath(__file__))
# Speech recognizers often mishear the name, so accept close variants
WAKE = ["jarvis", "jervis", "travis", "garvis"]

status = {"v": 0, "state": "standby", "text": ""}


def set_status(state, text=""):
    status["state"] = state
    status["text"] = text
    status["v"] += 1


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/status"):
            body = json.dumps(status).encode()
            ctype = "application/json"
        else:
            with open(os.path.join(HERE, "jarvis_hud.html"), "rb") as f:
                body = f.read()
            ctype = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def serve():
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()


def speak(text):
    print("Jarvis:", text)
    set_status("speaking", text)
    subprocess.run(["termux-tts-speak", text])


def show_hud():
    subprocess.run(["termux-open-url", f"http://127.0.0.1:{PORT}/"])


def go_home():
    subprocess.run(
        ["am", "start", "-a", "android.intent.action.MAIN", "-c", "android.intent.category.HOME"],
        capture_output=True,
    )


def heard_wake(text):
    low = text.lower()
    return any(w in low for w in WAKE)


def after_wake_word(text):
    low = text.lower()
    for w in WAKE:
        if w in low:
            return low.split(w, 1)[1].strip(" ,.!?")
    return ""


def session(first_command=""):
    show_hud()
    time.sleep(1.5)
    text = first_command
    if not text:
        speak("Yes?")
    misses = 0
    while True:
        if not text:
            set_status("listening", "")
            text = jarvis2.listen()
            if not text:
                misses += 1
                if misses >= 2:
                    break
                continue
        misses = 0
        low = text.lower()
        print("You:", text)
        if any(p in low for p in ["goodbye", "that's all", "thats all", "go to sleep", "stand by"]):
            speak("Standing by.")
            break
        if "shut down" in low:
            speak("Shutting down.")
            subprocess.run(["termux-wake-unlock"])
            os._exit(0)
        set_status("thinking", text)
        speak(jarvis2.process(text))
        text = ""
    set_status("standby", "Say \u201cHey Jarvis\u201d to wake me")
    time.sleep(1)
    go_home()


def main():
    if not jarvis2.API_KEY:
        print("Set your key first: export GEMINI_API_KEY='your_key'")
        return
    subprocess.run(["termux-wake-lock"])
    threading.Thread(target=serve, daemon=True).start()
    set_status("standby", "Say \u201cHey Jarvis\u201d to wake me")
    print("Jarvis is waiting for the wake word. HUD at http://127.0.0.1:%d/" % PORT)
    while True:
        text = jarvis2.listen()
        if text and heard_wake(text):
            session(after_wake_word(text))
        else:
            time.sleep(0.3)


if __name__ == "__main__":
    main()
