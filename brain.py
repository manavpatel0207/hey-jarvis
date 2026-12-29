#!/usr/bin/env python3
"""
Hey Jarvis V2 - Smart brain

Understands natural Hinglish/English instead of only fixed commands,
remembers facts about the user, and can optionally use an LLM.

Offline brain (always on, no key, nothing leaves the computer):
  "mera naam Manav hai"          -> remembers your name
  "mera naam kya hai"            -> recalls it
  "youtube kholo"                -> opens YouTube
  "best laptop under 60000 dhundho" -> searches the web
  "kal assignment yaad dilana"   -> saves a reminder
  "25 guna 4 kitna hota hai"     -> calculates

Optional LLM brain (smarter, needs your own API key):
  export JARVIS_LLM_API_KEY="your-key"
  export JARVIS_LLM_MODEL="gpt-4o-mini"          (optional)
  export JARVIS_LLM_BASE_URL="https://api.openai.com/v1"  (optional)

The key is read from the environment only. It is never saved in the
repo, never printed, and the LLM can only choose from Jarvis's own
safe commands - it cannot run code on your computer.
"""
import json
import os
import re
import urllib.request

KNOWN_SITES = {
    "youtube": "youtube.com", "google": "google.com", "github": "github.com",
    "instagram": "instagram.com", "facebook": "facebook.com",
    "whatsapp": "web.whatsapp.com", "gmail": "mail.google.com",
    "linkedin": "linkedin.com", "twitter": "x.com", "x": "x.com",
}

ALLOWED_LLM_COMMANDS = (
    "time", "date", "calculate ", "search ", "browse ", "open ",
    "note ", "reminder ", "notes", "reminders", "system info", "help", "research ", "read ", "compare ",
)


def interpret(text, data):
    """Return ('command', cmd), ('reply', text) or None if not understood."""
    raw = text.strip()
    cmd = raw.lower().strip(" .!?")
    memory = data.setdefault("memory", {})

    # --- Memory: remember / recall / forget ---
    m = re.match(r"(?:mera naam|my name is)\s+(.+)", cmd)
    if m and "kya" not in cmd:
        memory["name"] = re.sub(r"\s+hai$", "", m.group(1).strip()).title()
        return ("reply", f"Yaad kar liya, Boss. Aapka naam {memory['name']} hai.")
    if cmd in ("mera naam kya hai", "what is my name", "mera naam batao"):
        if memory.get("name"):
            return ("reply", f"Boss, aapka naam {memory['name']} hai.")
        return ("reply", "Boss, aapne abhi tak naam bataya nahi. Bolo: mera naam ... hai")
    m = re.match(r"(?:yaad rakho|remember)\s+(?:ki\s+)?(.+)", cmd)
    if m:
        memory.setdefault("facts", []).append(m.group(1).strip())
        return ("reply", f"Yaad kar liya, Boss: {m.group(1).strip()}")
    if cmd in ("kya yaad hai", "what do you remember", "meri memory"):
        facts = memory.get("facts", [])
        parts = ([f"Naam: {memory['name']}"] if memory.get("name") else []) + facts
        if parts:
            return ("reply", "Boss, mujhe ye yaad hai: " + "; ".join(parts))
        return ("reply", "Boss, abhi kuch yaad nahi hai. Bolo: yaad rakho ...")
    if cmd in ("sab bhool jao", "forget everything", "memory delete karo"):
        data["memory"] = {}
        return ("reply", "Done Boss. Saari memory delete kar di.")

    # --- Friendly conversation ---
    if cmd in ("kaise ho", "how are you", "kaisa hai"):
        name = memory.get("name", "Boss")
        return ("reply", f"Main badhiya hoon, {name}. Boliye, kya karna hai?")
    if cmd in ("tum kaun ho", "who are you", "tumhara naam kya hai"):
        return ("reply", "Main Hey Jarvis hoon, Boss ka personal assistant.")
    if cmd in ("thank you", "thanks", "shukriya", "dhanyavaad"):
        return ("reply", "Anytime, Boss.")

    # --- Natural maths: "25 guna 4 kitna hota hai" ---
    m = re.search(r"(\d+(?:\.\d+)?)\s*(guna|times|plus|jod|minus|ghata|bhag|divide|[-+*/x])\s*(\d+(?:\.\d+)?)", cmd)
    if m:
        ops = {"guna": "*", "times": "*", "x": "*", "plus": "+", "jod": "+",
               "minus": "-", "ghata": "-", "bhag": "/", "divide": "/"}
        op = ops.get(m.group(2), m.group(2))
        return ("command", f"calculate {m.group(1)}{op}{m.group(3)}")

    # --- Open a known site/app naturally ---
    m = re.match(r"(.+?)\s+(?:kholo|khol do|open karo|chalao)$", cmd)
    if m:
        target = m.group(1).strip()
        if target in KNOWN_SITES:
            return ("command", f"open {KNOWN_SITES[target]}")
        if "." in target and " " not in target:
            return ("command", f"open {target}")
        return ("command", f"open app {target.title()}")
    m = re.match(r"open\s+(.+)", cmd)
    if m and m.group(1).strip() in KNOWN_SITES:
        return ("command", f"open {KNOWN_SITES[m.group(1).strip()]}")

    # --- Search naturally ---
    m = re.match(r"(.+?)\s+(?:dhundho|khojo|search karo|dhundh do)$", cmd)
    if m:
        return ("command", f"search {m.group(1).strip()}")
    m = re.match(r"(?:search karo|dhundho)\s+(.+)", cmd)
    if m:
        return ("command", f"search {m.group(1).strip()}")

    # --- Reminder / note naturally ---
    m = re.match(r"(.+?)\s+(?:yaad dilana|yaad dila dena|remind karna)$", cmd)
    if m:
        return ("command", f"reminder {m.group(1).strip()}")
    m = re.match(r"(?:likh lo|note kar lo|note karo)\s+(.+)", cmd)
    if m:
        return ("command", f"note {m.group(1).strip()}")

    # --- Research naturally ---
    m = re.match(r"(.+?)\s+(?:ke baare mein batao|ke bare me batao|par research karo)$", cmd)
    if m:
        return ("command", f"research {m.group(1).strip()}")
    m = re.match(r"(.+?)\s+vs\s+(.+?)\s+(?:compare karo|mein kaun better hai)$", cmd)
    if m:
        return ("command", f"compare {m.group(1).strip()} vs {m.group(2).strip()}")

    # --- Optional LLM brain ---
    llm = ask_llm(raw, data)
    if llm:
        return llm
    return None


def ask_llm(text, data):
    """Ask an OpenAI-compatible LLM to pick one safe Jarvis command or reply.

    Returns None when no API key is set or anything goes wrong, so the
    offline brain stays in charge by default.
    """
    api_key = os.environ.get("JARVIS_LLM_API_KEY", "").strip()
    if not api_key:
        return None
    base_url = os.environ.get("JARVIS_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("JARVIS_LLM_MODEL", "gpt-4o-mini")
    memory = data.get("memory", {})
    prompt = (
        "You are Hey Jarvis, a personal assistant. The user speaks Hinglish/English. "
        f"Known memory: {json.dumps(memory)}. "
        "Reply with ONLY one line. Either a command from this list: "
        "time | date | calculate <maths> | search <query> | open <website> | "
        "open app <name> | note <text> | reminder <text> | notes | reminders | "
        "system info | help — or a short friendly reply starting with 'reply: '.\n"
        f"User: {text}"
    )
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 120,
    }).encode()
    request = urllib.request.Request(
        f"{base_url}/chat/completions", data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
        answer = payload["choices"][0]["message"]["content"].strip()
    except Exception:
        return None
    if answer.lower().startswith("reply:"):
        return ("reply", answer[6:].strip())
    if answer.lower().startswith(ALLOWED_LLM_COMMANDS):
        return ("command", answer)
    return None
