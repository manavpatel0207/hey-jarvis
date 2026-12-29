#!/usr/bin/env python3
"""
JARVIS V0 - Text version
Boss ka personal AI assistant project.
Run: python3 jarvis.py
Type 'help' to see commands, 'exit' to quit.
"""
import datetime
import json
import os
import platform
import subprocess
import sys
import urllib.parse

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jarvis_data.json")


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return {"notes": [], "reminders": []}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def speak(text):
    """Print always; on Mac also speak aloud if JARVIS_VOICE=1."""
    print(f"JARVIS: {text}")
    if os.environ.get("JARVIS_VOICE") == "1" and platform.system() == "Darwin":
        subprocess.run(["say", "-v", "Daniel", text], check=False)


def handle(command, data):
    cmd = command.strip().lower()
    now = datetime.datetime.now()

    if cmd in ("exit", "quit", "bye", "band karo"):
        speak("Goodbye, Boss.")
        return False

    if cmd in ("help", "commands", "kya kar sakte ho"):
        speak("Yes Boss. I can tell the time and date, calculate, save notes and reminders, "
              "show system information, open websites or apps, and browse the web. "
              "Try: 'time', 'calculate 25*4', 'search best python tutorials', "
              "'browse youtube.com', 'note kal assignment submit karna hai', 'open app Safari'.")

    elif "time" in cmd or "samay" in cmd or "baje" in cmd:
        speak(f"Boss, abhi {now.strftime('%I:%M %p')} baje hain.")

    elif "date" in cmd or "tarikh" in cmd or "aaj kya" in cmd:
        speak(f"Aaj {now.strftime('%A, %d %B %Y')} hai.")

    elif cmd.startswith("calculate ") or cmd.startswith("calc "):
        expr = cmd.split(" ", 1)[1]
        allowed = set("0123456789+-*/(). %")
        if set(expr) <= allowed:
            try:
                speak(f"Answer is {eval(expr)}.")  # safe: only digits/operators allowed
            except Exception:
                speak("Sorry Boss, ye calculate nahi ho paya.")
        else:
            speak("Sirf numbers aur + - * / use karo, Boss.")

    elif cmd.startswith("note "):
        note = command.strip()[5:]
        data["notes"].append({"text": note, "at": now.isoformat(timespec="seconds")})
        save_data(data)
        speak(f"Note saved: {note}")

    elif cmd in ("notes", "show notes", "mere notes"):
        if data["notes"]:
            speak("Your notes, Boss:")
            for i, n in enumerate(data["notes"], 1):
                print(f"  {i}. {n['text']}")
        else:
            speak("Abhi koi note nahi hai, Boss.")

    elif cmd.startswith("remind ") or cmd.startswith("reminder "):
        text = command.strip().split(" ", 1)[1]
        data["reminders"].append({"text": text, "at": now.isoformat(timespec="seconds")})
        save_data(data)
        speak(f"Reminder saved: {text}")

    elif cmd in ("reminders", "show reminders"):
        if data["reminders"]:
            speak("Your reminders, Boss:")
            for i, r in enumerate(data["reminders"], 1):
                print(f"  {i}. {r['text']}")
        else:
            speak("Abhi koi reminder nahi hai, Boss.")

    elif "system" in cmd or "mac" in cmd and "info" in cmd:
        speak(f"You are on {platform.system()} {platform.release()}, "
              f"machine {platform.machine()}, Python {platform.python_version()}.")

    elif cmd.startswith(("search ", "google ", "browse ", "dhundho ", "khojo ")):
        query = command.strip().split(" ", 1)[1]
        if "." in query and " " not in query:
            url = query if query.startswith("http") else f"https://{query}"
        else:
            url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
        if platform.system() == "Darwin":
            subprocess.run(["open", url], check=False)
            speak(f"Browsing, Boss: {query}")
        else:
            speak(f"Boss, browser Mac par khulega. Link ready hai: {url}")

    elif cmd.startswith("open app "):
        app = command.strip()[9:]
        if platform.system() == "Darwin":
            subprocess.run(["open", "-a", app], check=False)
            speak(f"Opening {app}, Boss.")
        else:
            speak(f"Boss, app kholna Mac par chalega. Command ready hai: open app {app}")

    elif cmd.startswith("open "):
        site = command.strip()[5:]
        url = site if site.startswith("http") else f"https://{site}"
        if platform.system() == "Darwin":
            subprocess.run(["open", url], check=False)
            speak(f"Opening {site}, Boss.")
        else:
            speak(f"Boss, website Mac par khulegi. Command ready hai: {url}")

    elif cmd in ("hello", "hi", "hey jarvis", "jarvis"):
        speak("Yes Boss. Boliye, kya karna hai?")

    else:
        speak("Sorry Boss, ye command abhi nahi samjha. 'help' likho, main batata hoon main kya kar sakta hoon.")

    return True


def main():
    data = load_data()
    speak("JARVIS online. Yes Boss, boliye kya karna hai? ('help' for commands)")
    while True:
        try:
            command = input("Boss: ")
        except (EOFError, KeyboardInterrupt):
            speak("Goodbye, Boss.")
            break
        if command.strip() and not handle(command, data):
            break


if __name__ == "__main__":
    main()
