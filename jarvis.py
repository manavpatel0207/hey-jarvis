#!/usr/bin/env python3
"""
Hey Jarvis V5 - Full agent
Say "Hey Jarvis", he replies "Yes Boss", then give the command.
Run text mode:  python3 jarvis.py
Run voice mode: python3 voice_jarvis.py   (Mac, see README)
Type 'help' to see commands, 'exit' to quit.
"""
import ast
import datetime
import json
import operator
import os
import platform
import subprocess
import urllib.parse

try:
    import brain
    import browser_agent
    import agent as agent_module
except ImportError:  # brain.py sits next to jarvis.py in the repo
    brain = None
    browser_agent = None
    agent_module = None

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jarvis_data.json")

DEFAULT_SETTINGS = {
    "wake_name": "hey jarvis",
    "reply": "Yes Boss",
    "voice": "Daniel",       # macOS voice name; user can change it
    "voice_rate": 175,       # words per minute
    "language": "en-IN",     # speech recognition language
    "speak_aloud": True,     # speak replies on Mac
}


def default_data():
    return {
        "notes": [],
        "reminders": [],
        "settings": dict(DEFAULT_SETTINGS),
        "custom_commands": {},   # "study mode" -> "note study time"
        "memory": {},            # facts Jarvis remembers about the user
        "timetable": {},         # student mode: day -> [lectures]
    }


def load_data():
    data = default_data()
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            saved = json.load(f)
        data.update(saved)
        settings = dict(DEFAULT_SETTINGS)
        settings.update(saved.get("settings", {}))
        data["settings"] = settings
    return data


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def settings_of(data):
    settings = dict(DEFAULT_SETTINGS)
    settings.update((data or {}).get("settings", {}))
    return settings


def speak(text, data=None):
    """Print always; on a Mac also speak aloud in the user's chosen voice."""
    print(f"JARVIS: {text}")
    settings = settings_of(data)
    voice_on = os.environ.get("JARVIS_VOICE", "1" if settings["speak_aloud"] else "0") == "1"
    if voice_on and platform.system() == "Darwin":
        subprocess.run(
            ["say", "-v", str(settings["voice"]), "-r", str(settings["voice_rate"]), text],
            check=False,
        )


_SAFE_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def safe_calculate(expr):
    """Evaluate simple maths without eval()."""
    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPS:
            return _SAFE_OPS[type(node.op)](evaluate(node.left), evaluate(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_OPS:
            return _SAFE_OPS[type(node.op)](evaluate(node.operand))
        raise ValueError("unsupported expression")
    return evaluate(ast.parse(expr, mode="eval"))


def handle(command, data, _depth=0):
    data.setdefault("notes", [])
    data.setdefault("reminders", [])
    data.setdefault("custom_commands", {})
    data.setdefault("memory", {})
    data.setdefault("timetable", {})
    data["settings"] = settings_of(data)
    settings = data["settings"]

    cmd = command.strip().lower()
    now = datetime.datetime.now()

    if cmd in ("exit", "quit", "bye", "band karo", "stop"):
        speak("Goodbye, Boss.", data)
        return False

    # --- User's own custom commands run first ---
    if _depth == 0 and cmd in data["custom_commands"]:
        return handle(data["custom_commands"][cmd], data, _depth=1)

    if cmd.startswith("add command ") and "=" in command:
        phrase, action = command.strip()[12:].split("=", 1)
        phrase, action = phrase.strip().lower(), action.strip()
        if phrase and action:
            data["custom_commands"][phrase] = action
            save_data(data)
            speak(f"Done Boss. Ab '{phrase}' bolne par main '{action}' karunga.", data)
        else:
            speak("Boss, aise likho: add command study mode = note study time", data)

    elif cmd in ("my commands", "custom commands", "meri commands"):
        if data["custom_commands"]:
            speak("Your custom commands, Boss:", data)
            for phrase, action in data["custom_commands"].items():
                print(f"  '{phrase}' -> {action}")
        else:
            speak("Abhi koi custom command nahi hai, Boss. "
                  "Try: add command study mode = note study time", data)

    elif cmd.startswith("set voice "):
        settings["voice"] = command.strip()[10:].strip()
        save_data(data)
        speak(f"{settings['reply']}. Ab meri awaaz {settings['voice']} hai.", data)

    elif cmd.startswith("set voice rate "):
        try:
            settings["voice_rate"] = max(80, min(320, int(cmd.split()[-1])))
            save_data(data)
            speak(f"{settings['reply']}. Voice speed {settings['voice_rate']} set ho gayi.", data)
        except ValueError:
            speak("Boss, number likho: set voice rate 175", data)

    elif cmd.startswith("set reply "):
        settings["reply"] = command.strip()[10:].strip()
        save_data(data)
        speak(f"{settings['reply']}. Boliye, kya karna hai?", data)

    elif cmd.startswith("set wake name "):
        settings["wake_name"] = command.strip()[14:].strip().lower()
        save_data(data)
        speak(f"{settings['reply']}. Ab mujhe '{settings['wake_name']}' bolkar jagana.", data)

    elif cmd in ("settings", "meri settings"):
        speak(f"Wake name: {settings['wake_name']}, reply: {settings['reply']}, "
              f"voice: {settings['voice']}, speed: {settings['voice_rate']}, "
              f"language: {settings['language']}.", data)

    elif cmd in ("help", "commands", "kya kar sakte ho"):
        speak(f"{settings['reply']}. I can tell the time and date, calculate, save notes "
              "and reminders, show system information, open websites or apps, and browse "
              "the web. You can also set your own commands and change my voice. "
              "Try: 'time', 'calculate 25*4', 'search best python tutorials', "
              "'add command study mode = note study time', 'set voice Daniel'.", data)

    elif cmd in ("time", "samay", "kitne baje hain", "time batao", "samay batao") or "kitne baje" in cmd:
        speak(f"Boss, abhi {now.strftime('%I:%M %p')} baje hain.", data)

    elif "date" in cmd or "tarikh" in cmd or "aaj kya" in cmd:
        speak(f"Aaj {now.strftime('%A, %d %B %Y')} hai.", data)

    elif cmd.startswith("calculate ") or cmd.startswith("calc "):
        expr = cmd.split(" ", 1)[1]
        try:
            speak(f"Answer is {safe_calculate(expr)}.", data)
        except Exception:
            speak("Sorry Boss, ye calculate nahi ho paya. Sirf numbers aur + - * / use karo.", data)

    elif cmd.startswith("note "):
        note = command.strip()[5:]
        data["notes"].append({"text": note, "at": now.isoformat(timespec="seconds")})
        save_data(data)
        speak(f"Note saved: {note}", data)

    elif cmd in ("notes", "show notes", "mere notes"):
        if data["notes"]:
            speak("Your notes, Boss:", data)
            for i, n in enumerate(data["notes"], 1):
                print(f"  {i}. {n['text']}")
        else:
            speak("Abhi koi note nahi hai, Boss.", data)

    elif cmd.startswith("remind ") or cmd.startswith("reminder "):
        text = command.strip().split(" ", 1)[1]
        data["reminders"].append({"text": text, "at": now.isoformat(timespec="seconds")})
        save_data(data)
        speak(f"Reminder saved: {text}", data)

    elif cmd in ("reminders", "show reminders"):
        if data["reminders"]:
            speak("Your reminders, Boss:", data)
            for i, r in enumerate(data["reminders"], 1):
                print(f"  {i}. {r['text']}")
        else:
            speak("Abhi koi reminder nahi hai, Boss.", data)

    elif "system" in cmd or ("mac" in cmd and "info" in cmd):
        speak(f"You are on {platform.system()} {platform.release()}, "
              f"machine {platform.machine()}, Python {platform.python_version()}.", data)

    elif cmd.startswith("agent ") and agent_module:
        task = command[6:].strip()
        report = agent_module.run_agent(
            task, data, lambda step: handle(step, data, _depth=1))
        save_data(data)
        print(report)
        speak("Agent ka kaam ho gaya, Boss." if "Done Boss" in report
              else "Boss, agent report dekh lo.", data)
    elif cmd in ("action log", "log dikhao", "kya kya kiya"):
        entries = data.get("action_log", [])[-10:]
        if entries:
            for e in entries:
                print(f"{e['time']}  {e['status']}  {e['step']}")
            speak(f"Boss, last {len(entries)} actions dikha diye.", data)
        else:
            speak("Boss, action log abhi khaali hai.", data)
    elif cmd in ("morning briefing", "briefing", "subah ki briefing", "aaj ka plan"):
        now = datetime.datetime.now()
        name = data.get("memory", {}).get("name", "Boss")
        day = now.strftime("%A").lower()
        lectures = data.get("timetable", {}).get(day, [])
        lines = [f"Good morning {name}. Aaj {now.strftime('%A, %d %B')} hai, "
                 f"time {now.strftime('%I:%M %p')}."]
        lines.append("Aaj ke lectures: " + (", ".join(lectures) if lectures else "koi lecture set nahi hai"))
        reminders = data.get("reminders", [])
        lines.append("Reminders: " + (", ".join(r["text"] for r in reminders[-3:]) if reminders else "koi reminder nahi"))
        speak(" ".join(lines), data)
    elif cmd.startswith("timetable "):
        # timetable monday 9 baje maths
        rest = command[10:].strip()
        parts = rest.split(None, 1)
        if len(parts) == 2:
            day, lecture = parts[0].lower(), parts[1]
            data.setdefault("timetable", {}).setdefault(day, []).append(lecture)
            save_data(data)
            speak(f"Done Boss. {day.title()} ko {lecture} timetable mein add kar diya.", data)
        else:
            speak("Boss, aise bolo: timetable monday 9 baje maths", data)
    elif cmd in ("aaj ke lectures", "today lectures", "mera timetable", "timetable"):
        day = datetime.datetime.now().strftime("%A").lower()
        lectures = data.get("timetable", {}).get(day, [])
        if lectures:
            speak(f"Boss, aaj ({day.title()}) ke lectures: " + ", ".join(lectures), data)
        else:
            speak("Boss, aaj ka timetable set nahi hai. Bolo: timetable "
                  f"{day} 9 baje maths", data)
    elif cmd.startswith("research ") and browser_agent:
        topic = command[9:].strip()
        speak(f"Research kar raha hoon, Boss: {topic}", data)
        try:
            print(browser_agent.research(topic))
        except Exception as error:
            speak(f"Sorry Boss, research nahi ho payi: {error}", data)
    elif cmd.startswith("read ") and browser_agent:
        target = command[5:].strip()
        try:
            title, summary = browser_agent.read_page(target)
            speak(f"Boss, page hai: {title}", data)
            print(summary)
        except Exception as error:
            speak(f"Sorry Boss, page nahi khula: {error}", data)
    elif cmd.startswith("compare ") and browser_agent:
        rest = command[8:].strip()
        sides = [part.strip() for part in rest.lower().split(" vs ")]
        if len(sides) == 2 and all(sides):
            speak(f"Compare kar raha hoon, Boss: {sides[0]} vs {sides[1]}", data)
            try:
                print(browser_agent.compare(sides[0], sides[1]))
            except Exception as error:
                speak(f"Sorry Boss, compare nahi ho paya: {error}", data)
        else:
            speak("Boss, aise bolo: compare iphone vs samsung", data)
    elif cmd.startswith(("search ", "google ", "browse ", "dhundho ", "khojo ")):
        query = command.strip().split(" ", 1)[1]
        if "." in query and " " not in query:
            url = query if query.startswith("http") else f"https://{query}"
        else:
            url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
        if platform.system() == "Darwin":
            subprocess.run(["open", url], check=False)
            speak(f"Browsing, Boss: {query}", data)
        else:
            speak(f"Boss, browser Mac par khulega. Link ready hai: {url}", data)

    elif cmd.startswith("open app "):
        app = command.strip()[9:]
        if platform.system() == "Darwin":
            subprocess.run(["open", "-a", app], check=False)
            speak(f"Opening {app}, Boss.", data)
        else:
            speak(f"Boss, app kholna Mac par chalega. Command ready hai: open app {app}", data)

    elif cmd.startswith("open "):
        site = command.strip()[5:]
        url = site if site.startswith("http") else f"https://{site}"
        if platform.system() == "Darwin":
            subprocess.run(["open", url], check=False)
            speak(f"Opening {site}, Boss.", data)
        else:
            speak(f"Boss, website Mac par khulegi. Command ready hai: {url}", data)

    elif cmd in ("hello", "hi", "hey jarvis", "jarvis", settings["wake_name"]):
        speak(f"{settings['reply']}. Boliye, kya karna hai?", data)

    else:
        understood = brain.interpret(command, data) if brain else None
        if understood and understood[0] == "command":
            save_data(data)
            return handle(understood[1], data, _depth=1)
        if understood and understood[0] == "reply":
            save_data(data)
            speak(understood[1], data)
        else:
            speak("Sorry Boss, ye command abhi nahi samjha. 'help' likho, main batata hoon "
                  "main kya kar sakta hoon.", data)

    return True


def main():
    data = load_data()
    settings = settings_of(data)
    speak(f"Hey Jarvis V5 online. {settings['reply']}, boliye kya karna hai? ('help' for commands)", data)
    while True:
        try:
            command = input("Boss: ")
        except (EOFError, KeyboardInterrupt):
            speak("Goodbye, Boss.", data)
            break
        if command.strip() and not handle(command, data):
            break


if __name__ == "__main__":
    main()
