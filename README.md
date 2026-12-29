# Hey Jarvis

**Say "Hey Jarvis". He replies "Yes Boss". Then just give the command.**

Hey Jarvis is a Tony Stark-inspired personal AI assistant being built in the open. The goal is simple: one assistant that works on your phone and your computer, understands how you actually speak (English, Hindi and Hinglish), browses the web for you, and gets real tasks done from a single voice command — while you stay in full control.

> Status: **V5 is live — full agent.** One command, many steps: Jarvis plans, executes, logs every action, and stops for your confirmation on anything sensitive. Built in public, one version at a time: V0 → V5.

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

## What works today (V5)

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
| `add command study mode = note study time` | Creates your own custom command |
| `study mode` | Runs your custom command |
| `set voice Samantha` | Changes the response voice |
| `set voice rate 160` | Changes speaking speed |
| `set reply Ji Boss` | Changes the wake reply |
| `set wake name friday` | Changes the wake name |
| `settings` / `my commands` | Shows your setup |
| `mera naam Manav hai` | Jarvis remembers your name |
| `mera naam kya hai` / `kya yaad hai` | Jarvis recalls his memory |
| `yaad rakho kal college 9 baje hai` | Saves a fact |
| `youtube kholo` / `best laptop dhundho` | Natural Hinglish commands |
| `25 guna 4 kitna hota hai` | Natural maths |
| `kaise ho` | Friendly conversation |
| `research best laptop under 60000` | Jarvis searches and brings top results |
| `laptop ke baare mein batao` | Same, in natural Hinglish |
| `read example.com` | Jarvis reads the page and summarises |
| `compare iphone vs samsung` | Side-by-side comparison |
| `morning briefing` | Date, lectures and reminders in one reply |
| `timetable monday 9 baje maths` | Student mode: save lectures |
| `aaj ke lectures` | Today's lectures |
| `agent morning briefing aur aaj ke lectures aur note college jana hai` | Full agent: plan + all steps |
| `action log` | Everything Jarvis did, with time |

## Run it

```bash
git clone https://github.com/manavpatel0207/hey-jarvis.git
cd hey-jarvis
python3 jarvis.py
```

Text mode needs no dependencies. Python 3.8+ is enough, and on a Mac replies are spoken aloud in your chosen voice.

### Voice mode (Mac)

```bash
pip3 install -r requirements-voice.txt
python3 voice_jarvis.py
```

Allow microphone permission when macOS asks. Then say **"Hey Jarvis"**, wait for **"Yes Boss"**, and give your command. Say "stop" to quit.

### App mode — phone + Mac (V4)

```bash
python3 app.py          # Mac: open http://127.0.0.1:8765
python3 app.py --lan    # phone too, same Wi-Fi, private token link
```

Open the link, add it to your home screen, and set Jarvis up inside the
app: wake name, response voice with preview, reply style and custom
commands. Same memory, notes and timetable on phone and Mac. The LAN
link carries a random token — never share it publicly. A native iOS app
is the next step after V5.

### Optional LLM brain

The offline brain works with no key. For smarter answers, set your own key before running:

```bash
export JARVIS_LLM_API_KEY="your-key"
python3 jarvis.py
```

Privacy note: voice recognition uses the free Google speech service through the SpeechRecognition library, so your spoken command is sent there to become text. Nothing else leaves your computer. An offline voice engine is on the roadmap.

## Roadmap

- **V1 — Voice (live):** "Hey Jarvis → Yes Boss", speech-to-text, spoken replies, Hinglish commands
- **Custom commands (live in V1):** every user sets their own commands — their own wake name, their own words for any task, and one phrase that runs a routine
- **Custom voice (live in V1):** every user changes the response audio — voice, speaking speed and reply style
- **V2 — Smart brain (live):** natural Hinglish/English understanding, long-term memory, optional LLM brain with your own API key (key stays in your environment, never in the repo; the LLM can only pick Jarvis's own safe commands)
- **V3 — Browser agent (live):** Jarvis browses by itself — research, read pages, compare. Read-only: he never logs in, submits forms or pays; buying and booking always need the Boss
- **V4 — Phone + Mac app (live):** HUD app, in-app setup (wake name, voice, custom commands), morning briefing, student mode. Native iOS app next after V5
- **V5 — Full agent (live):** One command, multi-step tasks planned, executed and logged by Jarvis; money, messages, deletions and logins always stop for the Boss's confirmation

## Next after V5

- Native iOS app (App Store) with wake phrase
- Offline voice engine
- Camera/screen vision
- Demo video and releases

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
