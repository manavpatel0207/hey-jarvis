# Hey Jarvis

**Say "Hey Jarvis". He replies "Yes Boss". Then just give the command.**

Hey Jarvis is a Tony Stark-inspired personal AI assistant being built in the open. The goal is simple: one assistant that works on your phone and your computer, understands how you actually speak (English, Hindi and Hinglish), browses the web for you, and gets real tasks done from a single voice command — while you stay in full control.

> Status: **V0 is live.** Voice, smart brain and full agent mode are on the roadmap below. Every version ships here first.

## Demo

```text
Hey Jarvis
JARVIS: Yes Boss. Boliye, kya karna hai?

Boss: search best python tutorials
JARVIS: Browsing, Boss: best python tutorials

Boss: calculate 25*4
JARVIS: Answer is 100.

Boss: note kal assignment submit karna hai
JARVIS: Note saved: kal assignment submit karna hai
```

## What works today (V0)

| Say / type | Jarvis does |
| --- | --- |
| `hey jarvis` | Replies "Yes Boss" |
| `time` / `date` | Tells the time and date |
| `calculate 25*4` | Maths, safely evaluated |
| `search <anything>` | Opens a web search in your browser |
| `browse <website>` | Opens the website |
| `open <website>` / `open app Safari` | Opens a site or a Mac app |
| `note <text>` / `notes` | Saves and shows notes |
| `reminder <text>` / `reminders` | Saves and shows reminders |
| `system info` | Shows system information |
| `help` | Lists commands |

## Run it

```bash
git clone https://github.com/manavpatel0207/hey-jarvis.git
cd hey-jarvis
python3 jarvis.py
```

No dependencies. Python 3.8+ is enough. On a Mac, `JARVIS_VOICE=1 python3 jarvis.py` also speaks replies aloud.

## Roadmap

- **V1 — Voice:** "Hey Jarvis → Yes Boss", speech-to-text and a British-style voice, Hinglish commands
- **Custom commands:** every user sets their own commands — their own wake name, their own words for any task, and one phrase that runs a whole routine (for example, "study mode" opens notes, starts a timer and silences notifications)
- **V2 — Smart brain:** LLM tool-calling, natural conversation, long-term memory
- **V3 — Browser agent:** Jarvis browses by itself — research, compare prices, read pages, prepare forms
- **V4 — Phone + computer:** One Jarvis everywhere, morning briefing, student mode (timetable, assignment reminders)
- **V5 — Full agent:** One command, multi-step tasks planned and finished by Jarvis

## Safety by design

- Full control stays with the user. Every permission can be turned off.
- Money, messages, deletions and logins always ask for confirmation first.
- Passwords and OTPs are never stored or spoken.
- No jailbreaks, no hacks — only official platform routes.
- "Stop" stops Jarvis. Every action is logged.

## Why another Jarvis?

Most Jarvis projects live only on a desktop, only in a browser tab, or only in one room. Hey Jarvis is being built voice-first for phone + computer together, Hinglish-first, with a browser agent and a safety log — and it is developed in public, version by version.

## Author

Built by [Manav Patel](https://github.com/manavpatel0207), Computer Engineering student at ADIT, Anand.

## License

MIT — see [LICENSE](LICENSE).
