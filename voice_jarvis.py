#!/usr/bin/env python3
"""
Hey Jarvis V1 - Voice mode (Mac first)

Flow:
  You:    "Hey Jarvis"
  Jarvis: "Yes Boss. Boliye, kya karna hai?"
  You:    "search best python tutorials"
  Jarvis: does it and speaks the reply in your chosen voice.

Setup (one time):
  pip3 install -r requirements-voice.txt
  python3 voice_jarvis.py

Mac will ask for microphone permission the first time. Allow it.
Say "stop" or press Ctrl+C to quit.

Privacy: speech recognition uses the free Google speech service through
the SpeechRecognition library, so your voice command is sent there to be
turned into text. Nothing else leaves your computer. An offline voice
engine is on the roadmap.
"""
import sys

import jarvis


def listen(recognizer, microphone, language):
    """Listen once and return the spoken text, or '' if nothing was heard."""
    import speech_recognition as sr

    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.4)
        print("Listening...")
        try:
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=12)
        except sr.WaitTimeoutError:
            return ""
    try:
        text = recognizer.recognize_google(audio, language=language)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        jarvis.speak("Sorry Boss, internet speech service tak nahi pahunch paya.")
        return ""
    print(f"Boss: {text}")
    return text.strip()


def main():
    try:
        import speech_recognition as sr
    except ImportError:
        print("Voice mode ke liye pehle ye chalao:")
        print("  pip3 install -r requirements-voice.txt")
        print("Tab tak text mode chalao: python3 jarvis.py")
        return 1

    data = jarvis.load_data()
    settings = jarvis.settings_of(data)
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()

    jarvis.speak(
        f"Hey Jarvis online. {settings['reply']}, "
        f"mujhe '{settings['wake_name']}' bolkar jagao.", data)

    while True:
        try:
            heard = listen(recognizer, microphone, settings["language"])
        except KeyboardInterrupt:
            jarvis.speak("Goodbye, Boss.", data)
            return 0

        if not heard:
            continue
        lowered = heard.lower()

        if lowered in ("stop", "band karo", "exit", "quit"):
            jarvis.speak("Goodbye, Boss.", data)
            return 0

        # Wake name anywhere in the sentence wakes Jarvis.
        if settings["wake_name"] in lowered or "jarvis" in lowered:
            # Anything after the wake name is treated as the command itself.
            tail = lowered.split(settings["wake_name"], 1)[-1].strip(" ,.")
            if tail and tail != lowered:
                if not jarvis.handle(tail, data):
                    return 0
                continue
            jarvis.speak(f"{settings['reply']}. Boliye, kya karna hai?", data)
            command = listen(recognizer, microphone, settings["language"])
            if command and not jarvis.handle(command, data):
                return 0
            settings = jarvis.settings_of(data)  # voice/reply may have changed
        else:
            # Not addressed to Jarvis; stay quiet.
            continue


if __name__ == "__main__":
    sys.exit(main())
