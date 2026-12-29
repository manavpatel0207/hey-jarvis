#!/usr/bin/env python3
"""
Hey Jarvis V5 - Full agent

One command, many steps. Jarvis makes a plan, shows it, runs each step,
logs every action, and stops if a step fails or needs the Boss.

  agent morning briefing aur aaj ke lectures aur note college jana hai
  agent research best laptop aur compare iphone vs samsung

Safety rules (never broken):
- Money, messages, deletions and logins are never done by the agent.
  Those steps are handed back to the Boss for confirmation.
- Every action is written to the action log ("action log" command).
- "stop" always stops Jarvis.
"""
import re
from datetime import datetime

SENSITIVE = ("pay", "payment", "bhejo", "send message", "message karo",
             "delete", "login", "password", "otp", "buy", "kharido", "order karo")


def make_plan(task):
    """Split one big task into ordered steps."""
    parts = re.split(r"\s+(?:aur phir|phir|aur|and then|then|and)\s+|;\s*", task.strip())
    return [p.strip() for p in parts if p.strip()]


def is_sensitive(step):
    lowered = step.lower()
    return any(word in lowered for word in SENSITIVE)


def run_agent(task, data, execute):
    """Plan and run a multi-step task.

    execute(step) runs one Jarvis command. Returns the report text.
    """
    steps = make_plan(task)
    if not steps:
        return "Boss, kaam batao. Example: agent morning briefing aur aaj ke lectures"
    log = data.setdefault("action_log", [])
    lines = [f"Boss, plan ready hai — {len(steps)} steps:"]
    for i, step in enumerate(steps, 1):
        lines.append(f"  {i}. {step}")
    done = 0
    for i, step in enumerate(steps, 1):
        if is_sensitive(step):
            lines.append(f"Step {i} roka: '{step}' — ye kaam Boss ki "
                         "confirmation ke bina nahi hoga.")
            log.append({"time": datetime.now().isoformat(timespec="seconds"),
                        "step": step, "status": "needs-confirmation"})
            break
        try:
            execute(step)
            done += 1
            log.append({"time": datetime.now().isoformat(timespec="seconds"),
                        "step": step, "status": "done"})
        except Exception as error:
            lines.append(f"Step {i} fail ho gaya: {error}. Yahi ruk gaya, Boss.")
            log.append({"time": datetime.now().isoformat(timespec="seconds"),
                        "step": step, "status": f"failed: {error}"})
            break
    if done == len(steps):
        lines.append(f"Done Boss. Saare {done} steps complete.")
    elif done:
        lines.append(f"Boss, {done}/{len(steps)} steps complete hue.")
    return "\n".join(lines)
