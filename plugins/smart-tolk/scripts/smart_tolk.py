#!/usr/bin/env python3
"""
smart_tolk.py - Tverrplattform tolkning, alias-håndtering og PreInvocation hook (Linux Mint & Windows)
Opprettholder aliases.json, rettelser.md og oversetter norske stier/skrivefeil automatisk.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


def get_base_dir() -> Path:
    env_dir = os.environ.get("SMART_TOLK_DIR")
    if env_dir:
        return Path(env_dir)
    if sys.platform == "win32":
        return Path(r"C:\Users\Arne\Documents\SmartTolk")
    return Path.home() / "Documents" / "SmartTolk"


def get_default_folders() -> dict[str, str]:
    home = Path.home()
    return {
        "skrivebord": str(home / "Desktop"),
        "skrivebordet": str(home / "Desktop"),
        "nedlastinger": str(home / "Downloads"),
        "nedlasting": str(home / "Downloads"),
        "dokumenter": str(home / "Documents"),
        "bilder": str(home / "Pictures"),
        "videoer": str(home / "Videos"),
        "musikk": str(home / "Music"),
        "hjem": str(home),
        "hjemmemappe": str(home),
    }


def load_aliases(alias_file: Path) -> dict[str, dict[str, str]]:
    data = {"contacts": {}, "commands": {}, "folders": {}, "custom": {}}
    if alias_file.exists():
        try:
            loaded = json.loads(alias_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                for key in data:
                    if isinstance(loaded.get(key), dict):
                        data[key] = loaded[key]
        except Exception:
            pass
    return data


def extract_prompt_from_stdin() -> str:
    if sys.stdin.isatty():
        return ""
    raw = sys.stdin.read().lstrip("\ufeff").strip()
    if not raw:
        return ""
    try:
        payload = json.loads(raw)
        if isinstance(payload, dict):
            for key in ("lastUserInput", "prompt", "message", "user_message", "input", "text", "query"):
                val = payload.get(key)
                if isinstance(val, str) and val.strip():
                    return val
                if isinstance(val, dict):
                    for subkey in ("text", "content", "prompt"):
                        if isinstance(val.get(subkey), str) and val[subkey].strip():
                            return val[subkey]
        elif isinstance(payload, str):
            return payload
    except Exception:
        return raw
    return ""


def run_hook(base_dir: Path, alias_file: Path, log_file: Path) -> int:
    prompt = extract_prompt_from_stdin()
    if not prompt.strip():
        print("{}")
        return 0

    data = load_aliases(alias_file)
    default_folders = get_default_folders()
    matches: list[tuple[str, str, str]] = []

    p_lower = prompt.lower()

    # Sjekk lagrede aliaser
    category_labels = {
        "contacts": "Kontakt / E-post",
        "commands": "Kommando",
        "folders": "Mappe",
        "custom": "Alias",
    }
    for cat, label in category_labels.items():
        for expr, val in data.get(cat, {}).items():
            if re.search(rf"(?<!\w){re.escape(expr.lower())}(?!\w)", p_lower):
                matches.append((expr, val, label))

    # Sjekk norske standardmapper hvis ikke allerede overstyrt
    matched_exprs = {m[0].lower() for m in matches}
    for expr, val in default_folders.items():
        if expr not in matched_exprs and re.search(rf"(?<!\w){re.escape(expr)}(?!\w)", p_lower):
            matches.append((expr, val, "Standardmappe"))

    if not matches:
        print("{}")
        return 0

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = ["[SmartTolk auto-tolkning] Følgende ord/syntaks/stier i brukerens melding ble automatisk oversatt (bruk disse direkte uten å spørre brukeren):"]
    with open(log_file, "a", encoding="utf-8") as lf:
        for expr, val, label in matches:
            lines.append(f'- "{expr}" => "{val}" ({label})')
            lf.write(f"- `{ts}` [{label}] `{expr}` -> `{val}`\n")

    out = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": "\n".join(lines)
                }
            }
        ],
        "terminationBehavior": "",
    }
    print(json.dumps(out, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="SmartTolk CLI for Linux Mint & Windows")
    parser.add_argument("--hook", action="store_true", help="Kjør som PreInvocation hook")
    sub = parser.add_subparsers(dest="cmd")

    p_learn = sub.add_parser("learn", help="Lær nytt alias")
    p_learn.add_argument("category", choices=["contacts", "commands", "folders", "custom"])
    p_learn.add_argument("expression")
    p_learn.add_argument("value")

    p_log = sub.add_parser("log", help="Logg automatisk rettelse")
    p_log.add_argument("written")
    p_log.add_argument("actual")
    p_log.add_argument("category", nargs="?", default="general")

    sub.add_parser("list", help="Vis lagrede aliaser og siste rettelser")

    args = parser.parse_args()
    base_dir = get_base_dir()
    base_dir.mkdir(parents=True, exist_ok=True)
    alias_file = base_dir / "aliases.json"
    log_file = base_dir / "rettelser.md"

    if args.hook:
        try:
            return run_hook(base_dir, alias_file, log_file)
        except Exception:
            print("{}")
            return 0

    if args.cmd == "learn":
        data = load_aliases(alias_file)
        data[args.category][args.expression.lower()] = args.value
        alias_file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Lærte {args.category}: '{args.expression}' -> '{args.value}'")
        return 0

    if args.cmd == "log":
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"- `{ts}` [{args.category}] `{args.written}` -> `{args.actual}`\n"
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(entry)
        print(f"Logget rettelse: '{args.written}' -> '{args.actual}'")
        return 0

    if args.cmd == "list":
        data = load_aliases(alias_file)
        print(f"SmartTolk-mappe: {base_dir}")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        if log_file.exists():
            lines = log_file.read_text(encoding="utf-8").splitlines()[-10:]
            print("\nSiste rettelser:")
            for ln in lines:
                print(" ", ln)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
