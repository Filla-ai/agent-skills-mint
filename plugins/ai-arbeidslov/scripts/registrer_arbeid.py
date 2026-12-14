#!/usr/bin/env python3
"""
registrer_arbeid.py - Tverrplattform registrering av arbeid for AI-Arbeidslov (Linux Mint & Windows)
Oppdaterer katalog.json, alias-katalog.txt, data.js og felles minne.
"""

import sys
import os
import json
import random
import argparse
from datetime import datetime
from pathlib import Path

def get_base_dir() -> Path:
    env_dir = os.environ.get("AI_ARBEIDSMINNE_DIR")
    if env_dir:
        return Path(env_dir)
    if sys.platform == "win32":
        return Path(r"C:\Users\Arne\Documents\AI-Arbeidsminne")
    return Path.home() / "Documents" / "AI-Arbeidsminne"

def main():
    parser = argparse.ArgumentParser(description="Registrer arbeid i AI-arbeidsminne (tverrplattform)")
    parser.add_argument("--alias", required=True, help="Kort alias")
    parser.add_argument("--kodeord", default="", help="Passord-alias / kodeord")
    parser.add_argument("--tittel", required=True, help="Tittel")
    parser.add_argument("--type", default="Program / Verktøy", dest="type_str", help="Type")
    parser.add_argument("--sti", required=True, help="Sti til fil eller prosjekt")
    parser.add_argument("--kort", required=True, help="Kort forklaring (1-2 setninger)")
    parser.add_argument("--lekmann", required=True, help="Lekmannsforklaring")
    parser.add_argument("--base-dir", default=None, help="Overstyr rotmappe")

    args = parser.parse_args()

    base_dir = Path(args.base_dir) if args.base_dir else get_base_dir()
    docs_dir = base_dir / "docs"
    base_dir.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)

    json_path = base_dir / "katalog.json"
    txt_path = base_dir / "alias-katalog.txt"
    docs_txt = docs_dir / "alias-katalog.txt"
    docs_json = docs_dir / "katalog.json"
    data_js = docs_dir / "data.js"

    # Kodeord generering hvis tomt
    kodeord = args.kodeord.strip()
    if not kodeord:
        ord1 = random.choice(["blaa", "klar", "rask", "trygg", "lyse", "sterk", "varm", "frisk"])
        ord2 = random.choice(["anker", "stjerne", "bro", "kompass", "varde", "kilde", "gnist", "topp"])
        tall = random.randint(10, 99)
        kodeord = f"{args.alias.lower()}-{ord1}-{ord2}-{tall}"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    entry = {
        "alias": args.alias.strip().lower(),
        "kodeord": kodeord,
        "tittel": args.tittel.strip(),
        "type": args.type_str.strip(),
        "sti": args.sti.strip(),
        "kortForklaring": args.kort.strip(),
        "lekmannsForklaring": args.lekmann.strip(),
        "dato": now_str
    }

    # Last eksisterende
    items = []
    if json_path.exists():
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                items = json.load(f)
        except Exception:
            items = []

    # Oppdater eller legg til
    existing_idx = None
    for i, it in enumerate(items):
        if it.get("alias") == entry["alias"]:
            existing_idx = i
            break

    if existing_idx is not None:
        items[existing_idx] = entry
        action = "Oppdaterte"
    else:
        items.append(entry)
        action = "La til"

    # Skriv JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)
    with open(docs_json, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)

    # Skriv data.js
    with open(data_js, "w", encoding="utf-8") as f:
        f.write("window.KATALOG_DATA = " + json.dumps(items, indent=2, ensure_ascii=False) + ";\n")

    # Skriv alias-katalog.txt
    lines = [
        "# ====================================================================",
        "# ALIAS-KATALOG & KODEORD – AI-ARBEIDSMINNE",
        "# ====================================================================",
        f"# Sist oppdatert: {now_str}",
        "#",
        ""
    ]
    for it in items:
        lines.append(f"[{it['alias'].upper()}] - {it['tittel']}")
        lines.append(f"  Kodeord:            {it['kodeord']}")
        lines.append(f"  Type:               {it['type']}")
        lines.append(f"  Sti:                {it['sti']}")
        lines.append(f"  Kort forklaring:    {it['kortForklaring']}")
        lines.append(f"  Lekmannsforklaring: {it['lekmannsForklaring']}")
        lines.append(f"  Dato:               {it.get('dato', '')}")
        lines.append("-" * 70)

    txt_content = "\n".join(lines) + "\n"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(txt_content)
    with open(docs_txt, "w", encoding="utf-8") as f:
        f.write(txt_content)

    print(f"{action} '{entry['alias']}' i katalog ({json_path})")

if __name__ == "__main__":
    main()
