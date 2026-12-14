#!/usr/bin/env python3
"""
Felles Arbeidsminne (Shared Working Memory & Task Handoff)
Lar Antigravity, Hermes og andre AI-agenter dele sanntidsstatus for aktive oppgaver
slik at en annen agent sømløst kan ta over hvis én går tom for API-kvote.
"""

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

env_dir = os.environ.get("AI_ARBEIDSMINNE_DIR")
if env_dir:
    BASE_DIR = Path(env_dir) / "arbeidsminne"
elif sys.platform == "win32":
    BASE_DIR = Path(r"C:\Users\Arne\Documents\AI-Arbeidsminne\arbeidsminne")
else:
    BASE_DIR = Path.home() / "Documents" / "AI-Arbeidsminne" / "arbeidsminne"
STATE_FILE = BASE_DIR / "state.json"
HANDOFF_FILE = BASE_DIR / "HANDOFF.md"


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        os.replace(tmp_path, path)
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


def load_state() -> dict:
    if not STATE_FILE.exists():
        return {
            "status": "idle",
            "active_agent": None,
            "goal": None,
            "cwd": None,
            "current_step": None,
            "completed_steps": [],
            "next_steps": [],
            "modified_files": [],
            "notes": [],
            "updated_at": None,
        }
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def render_handoff(state: dict) -> str:
    lines = [
        "# Felles Arbeidsminne – Aktiv Handoff",
        "",
        f"- **Status:** `{state.get('status', 'idle')}`",
        f"- **Sist aktiv agent:** `{state.get('active_agent') or 'ingen'}`",
        f"- **Sist oppdatert:** `{state.get('updated_at') or 'aldri'}`",
        f"- **Arbeidsmappe (CWD):** `{state.get('cwd') or 'ikke satt'}`",
        "",
        "## Mål",
        state.get("goal") or "_Ingen aktiv oppgave._",
        "",
        "## Nåværende steg",
        state.get("current_step") or "_Ingen._",
        "",
        "## Fullførte steg",
    ]
    completed = state.get("completed_steps") or []
    lines.extend([f"- [x] {s}" for s in completed] if completed else ["- _Ingen ennå._"])

    lines.extend(["", "## Neste steg"])
    nxt = state.get("next_steps") or []
    lines.extend([f"- [ ] {s}" for s in nxt] if nxt else ["- _Ikke spesifisert._"])

    lines.extend(["", "## Endrede / relevante filer"])
    files = state.get("modified_files") or []
    lines.extend([f"- `{p}`" for p in files] if files else ["- _Ingen registrert._"])

    lines.extend(["", "## Notater"])
    notes = state.get("notes") or []
    lines.extend([f"- {n}" for n in notes[-10:]] if notes else ["- _Ingen notater._"])
    lines.append("")
    return "\n".join(lines)


def save_state(state: dict) -> None:
    state["updated_at"] = now_iso()
    atomic_write(STATE_FILE, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
    atomic_write(HANDOFF_FILE, render_handoff(state))


def cmd_start(args: argparse.Namespace) -> None:
    state = {
        "status": "in_progress",
        "active_agent": args.agent,
        "goal": args.goal,
        "cwd": args.cwd or os.getcwd(),
        "current_step": args.step or "Startet oppgave",
        "completed_steps": [],
        "next_steps": list(args.next or []),
        "modified_files": [],
        "notes": [],
        "updated_at": now_iso(),
    }
    save_state(state)
    print(f"Startet arbeidsminne for {args.agent}: {args.goal}")


def cmd_checkpoint(args: argparse.Namespace) -> None:
    state = load_state()
    if state.get("status") == "idle" and not args.goal:
        state["status"] = "in_progress"
    if args.goal:
        state["goal"] = args.goal
    if args.cwd:
        state["cwd"] = args.cwd
    state["active_agent"] = args.agent

    if args.done:
        for item in args.done:
            if item not in state["completed_steps"]:
                state["completed_steps"].append(item)
            if item in state["next_steps"]:
                state["next_steps"].remove(item)

    if args.step:
        state["current_step"] = args.step

    if args.next is not None:
        for item in args.next:
            if item not in state["next_steps"] and item not in state["completed_steps"]:
                state["next_steps"].append(item)

    if args.file:
        for fpath in args.file:
            if fpath not in state["modified_files"]:
                state["modified_files"].append(fpath)

    if args.note:
        state["notes"].append(f"[{args.agent}] {args.note}")

    save_state(state)
    print(f"Checkpoint lagret av {args.agent} ({state['updated_at']})")


def cmd_finish(args: argparse.Namespace) -> None:
    state = load_state()
    state["status"] = "completed"
    state["active_agent"] = args.agent
    state["current_step"] = "Ferdig"
    if args.note:
        state["notes"].append(f"[{args.agent}] FERDIG: {args.note}")
    save_state(state)
    print(f"Oppgave markert som ferdig av {args.agent}.")


def cmd_status(_args: argparse.Namespace) -> None:
    if not HANDOFF_FILE.exists():
        print("Ingen aktiv handoff funnet.")
        return
    print(HANDOFF_FILE.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Felles arbeidsminne for Antigravity, Hermes m.fl.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_start = sub.add_parser("start", help="Start ny oppgave i arbeidsminnet")
    p_start.add_argument("--agent", required=True)
    p_start.add_argument("--goal", required=True)
    p_start.add_argument("--cwd", default=None)
    p_start.add_argument("--step", default=None)
    p_start.add_argument("--next", action="append", default=[])
    p_start.set_defaults(func=cmd_start)

    p_cp = sub.add_parser("checkpoint", help="Oppdater arbeidsminnet underveis")
    p_cp.add_argument("--agent", required=True)
    p_cp.add_argument("--goal", default=None)
    p_cp.add_argument("--cwd", default=None)
    p_cp.add_argument("--step", default=None)
    p_cp.add_argument("--done", action="append", default=[])
    p_cp.add_argument("--next", action="append", default=None)
    p_cp.add_argument("--file", action="append", default=[])
    p_cp.add_argument("--note", default=None)
    p_cp.set_defaults(func=cmd_checkpoint)

    p_fin = sub.add_parser("finish", help="Marker aktiv oppgave som ferdig")
    p_fin.add_argument("--agent", required=True)
    p_fin.add_argument("--note", default=None)
    p_fin.set_defaults(func=cmd_finish)

    p_stat = sub.add_parser("status", help="Vis gjeldende HANDOFF.md")
    p_stat.set_defaults(func=cmd_status)

    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
