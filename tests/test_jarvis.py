import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import jarvis


def run(command, capsys):
    data = {"notes": [], "reminders": []}
    jarvis.handle(command, data)
    return capsys.readouterr().out, data


def test_wake_reply(capsys):
    out, _ = run("hey jarvis", capsys)
    assert "Yes Boss" in out


def test_calculate(capsys):
    out, _ = run("calculate 25*4", capsys)
    assert "100" in out


def test_note_saved(capsys):
    out, data = run("note assignment submit karna hai", capsys)
    assert data["notes"][0]["text"] == "assignment submit karna hai"
    assert "Note saved" in out


def test_search_builds_url(capsys):
    out, _ = run("search tony stark jarvis", capsys)
    assert "tony+stark+jarvis" in out or "Browsing" in out


def test_custom_command(capsys):
    data = jarvis.default_data()
    jarvis.handle("add command study mode = note study time", data)
    capsys.readouterr()
    jarvis.handle("study mode", data)
    out = capsys.readouterr().out
    assert data["notes"][-1]["text"] == "study time"
    assert "Note saved" in out


def test_change_voice_and_reply(capsys):
    data = jarvis.default_data()
    jarvis.handle("set voice Samantha", data)
    jarvis.handle("set reply Ji Boss", data)
    capsys.readouterr()
    jarvis.handle("hey jarvis", data)
    out = capsys.readouterr().out
    assert data["settings"]["voice"] == "Samantha"
    assert "Ji Boss" in out


def test_safe_calculate_rejects_code(capsys):
    out, _ = run("calculate __import__('os')", capsys)
    assert "nahi ho paya" in out


def test_brain_memory(capsys):
    data = jarvis.default_data()
    jarvis.handle("mera naam Manav hai", data)
    capsys.readouterr()
    jarvis.handle("mera naam kya hai", data)
    assert "Manav" in capsys.readouterr().out


def test_brain_natural_maths(capsys):
    out, _ = run("25 guna 4 kitna hota hai", capsys)
    assert "100" in out


def test_brain_natural_open(capsys):
    out, _ = run("youtube kholo", capsys)
    assert "youtube" in out.lower()


def test_browser_agent_parsing(monkeypatch):
    import browser_agent
    monkeypatch.setattr(browser_agent, "_fetch",
                        lambda url: "<title>Example</title><p>Hello</p>")
    title, summary = browser_agent.read_page("example.com")
    assert title == "Example" and "Hello" in summary


def test_student_mode_and_briefing(capsys):
    import datetime
    data = jarvis.default_data()
    day = datetime.datetime.now().strftime("%A").lower()
    jarvis.handle(f"timetable {day} 9 baje maths", data)
    capsys.readouterr()
    jarvis.handle("aaj ke lectures", data)
    assert "maths" in capsys.readouterr().out
    jarvis.handle("morning briefing", data)
    assert "Good morning" in capsys.readouterr().out


def test_agent_multi_step(capsys):
    data = jarvis.default_data()
    jarvis.handle("agent note college jana hai aur reminder assignment", data)
    out = capsys.readouterr().out
    assert "Done Boss" in out
    assert data["notes"] and data["reminders"]
    assert len(data["action_log"]) == 2


def test_agent_stops_for_sensitive(capsys):
    data = jarvis.default_data()
    jarvis.handle("agent note test aur payment karo", data)
    assert "confirmation" in capsys.readouterr().out
