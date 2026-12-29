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
