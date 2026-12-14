#!/usr/bin/env python3
"""
route_skill.py - Smart Skill & Plugin Router for Antigravity, Hermes, Claude Code & Linux Mint
Analyserer brukerens oppgave og velger nøyaktig riktig skill, plugin og arbeidsflyt.
Støtter CLI-visning, JSON-output (--json), liste (--list) og PreInvocation hook (--hook).
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

RULES = [
    {
        "id": "publish_gate",
        "priority": 100,
        "primary": "publish-secret-redactor",
        "secondary": ["pr", "git-guardrails-claude-code", "code-review"],
        "patterns": [
            r"\bpublish\b", r"publiser", r"git\s+push", r"\bgithub\b", r"\bgitlab\b",
            r"\bdeploy\b", r"\bgist\b", r"offentlig", r"dele\s+på\s+nett", r"\brelease\b",
            r"commit.*push", r"last\s+opp.*git",
        ],
        "reason": "OBLIGATORISK SIKKERHETSPORT: Skann for API-nøkler, passord og tokens før publisering.",
    },
    {
        "id": "setup_skills",
        "priority": 90,
        "primary": "setup-matt-pocock-skills",
        "secondary": ["skill-and-plugin-selector", "writing-for-agents"],
        "patterns": [
            r"setup-matt-pocock", r"sett\s+opp\s+skills", r"konfigurer\s+repo",
            r"issue\s+tracker", r"triage-labels", r"agent\s+skills\s+setup",
        ],
        "reason": "Setter opp issue tracker, triage-labels og domenedokumentasjon for repoet.",
    },
    {
        "id": "bug_fix",
        "priority": 85,
        "primary": "diagnosing-bugs",
        "secondary": ["tdd", "code-review"],
        "patterns": [
            r"\bbug\b", r"\bfeil\b", r"krasj", r"\bcrash\b", r"exception", r"feilsøk",
            r"diagnos", r"fungerer\s+ikke", r"virker\s+ikke", r"\bbroken\b",
            r"\bfailing\b", r"\berror\b", r"traceback", r"minnelekkasje", r"regresjon",
        ],
        "reason": "Isoler rotårsaken vitenskapelig før kode endres, og verifiser med reproduserende test.",
    },
    {
        "id": "tdd_feature",
        "priority": 80,
        "primary": "tdd",
        "secondary": ["codebase-design", "code-review", "implement"],
        "patterns": [
            r"\btdd\b", r"test-first", r"rød-grønn", r"red-green", r"ny\s+funksjon",
            r"ny\s+feature", r"lag\s+en\b", r"bygg\s+en\b", r"implementer", r"skriv\s+kode",
            r"utvikle", r"skriv\s+test",
        ],
        "reason": "Test-drevet utvikling (rød-grønn-refaktorer) gir robuste moduler og færre regresjoner.",
    },
    {
        "id": "code_review",
        "priority": 78,
        "primary": "code-review",
        "secondary": ["code-reengineer-or-safe", "pr"],
        "patterns": [
            r"code\s+review", r"kodevurdering", r"gjennomgå\s+kod", r"review\s+changes",
            r"pr\s+review", r"sjekk\s+koden", r"review\s+branch", r"evaluer\s+kode",
        ],
        "reason": "Tosidig kodegjennomgang: følger endringene repoets standarder og opprinnelig spesifikasjon?",
    },
    {
        "id": "reengineer_or_safe",
        "priority": 77,
        "primary": "code-reengineer-or-safe",
        "secondary": ["code-review", "diagnosing-bugs"],
        "patterns": [
            r"reengineer", r"bør\s+koden\s+reengineres", r"er\s+koden\s+trygg",
            r"trygg\s+å\s+bruke", r"refactor\s+or\s+rewrite", r"omskrive\s+eller\s+beholde",
        ],
        "reason": "Statisk vurdering av sikkerhet og vedlikeholdbarhet: trygg å beholde vs bør skrives om.",
    },
    {
        "id": "architecture_design",
        "priority": 75,
        "primary": "codebase-design",
        "secondary": ["improve-codebase-architecture", "setup-ts-deep-modules", "domain-modeling"],
        "patterns": [
            r"arkitektur", r"moduldesign", r"dyp\s+modul", r"deep\s+module", r"abstraksjon",
            r"grensesnitt", r"refaktor", r"decoupling", r"testbarhet",
        ],
        "reason": "Design dype moduler med enkle grensesnitt, tydelige sømmer og innkapslet kompleksitet.",
    },
    {
        "id": "spec_and_tickets",
        "priority": 74,
        "primary": "to-spec",
        "secondary": ["to-tickets", "to-questionnaire", "software-factory", "implement-spec"],
        "patterns": [
            r"\bspec\b", r"spesifikasjon", r"kravspec", r"tickets", r"oppgaveplan",
            r"to-spec", r"to-tickets", r"software\s+factory",
        ],
        "reason": "Gjør ideer og krav om til tydelig spesifikasjon og gjennomførbare arbeidsoppgaver.",
    },
    {
        "id": "triage_issues",
        "priority": 73,
        "primary": "triage",
        "secondary": ["to-tickets", "setup-matt-pocock-skills"],
        "patterns": [
            r"\btriage\b", r"triager", r"needs-triage", r"prioriter\s+issues", r"github\s+issues",
        ],
        "reason": "Klassifiserer og merker saker med kanoniske triage-etiketter.",
    },
    {
        "id": "grilling",
        "priority": 72,
        "primary": "grilling",
        "secondary": ["grill-me", "grill-with-docs", "codebase-design"],
        "patterns": [
            r"grill\s+meg", r"grill-me", r"grilling", r"utfordre\s+ide", r"stress-?test",
            r"kritiser\s+planen", r"finn\s+huller",
        ],
        "reason": "Stresstester antakelser, kanttilfeller og designvalg før du implementerer.",
    },
    {
        "id": "domain_modeling",
        "priority": 70,
        "primary": "domain-modeling",
        "secondary": ["perfect-docs", "writing-for-agents"],
        "patterns": [
            r"domene", r"glossary", r"ordliste", r"fagspråk", r"\badr\b",
            r"arkitekturbeslutning", r"begreper", r"ubiquitous\s+language",
        ],
        "reason": "Bygger felles domenemodell med GLOSSARY.md og Architecture Decision Records.",
    },
    {
        "id": "research",
        "priority": 68,
        "primary": "research",
        "secondary": ["wayfinder", "wait-what", "domain-modeling"],
        "patterns": [
            r"undersøk", r"\bresearch\b", r"finn\s+ut\s+hvordan", r"hva\s+er\s+best\s+practice",
            r"sammenlign\s+bibliotek", r"utforsk\s+kodebasen",
        ],
        "reason": "Innhenter fakta fra primærkilder og kodebase før konklusjoner trekkes.",
    },
    {
        "id": "documentation",
        "priority": 66,
        "primary": "perfect-docs",
        "secondary": ["writing-for-agents", "writing-beats", "writing-fragments", "writing-shape"],
        "patterns": [
            r"dokumenter", r"skriv\s+docs", r"brukermanual", r"\breadme\b",
            r"dokumentasjon", r"quickstart", r"\bguide\b",
        ],
        "reason": "Strukturert dokumentasjon med verifiserte kodeeksempler og læringsrekkefølge.",
    },
    {
        "id": "agent_authoring",
        "priority": 65,
        "primary": "writing-for-agents",
        "secondary": ["skill-and-plugin-selector", "setup-matt-pocock-skills"],
        "patterns": [
            r"ny\s+skill", r"lag\s+en\s+skill", r"skriv\s+skill", r"agents\.md",
            r"claude\.md", r"skill\.md", r"velge\s+.*skill", r"velge\s+.*plugin",
        ],
        "reason": "Utforming av agent-instrukser, SKILL.md, plugins og ferdighetsruting.",
    },
    {
        "id": "pr_body",
        "priority": 64,
        "primary": "pr",
        "secondary": ["code-review", "publish-secret-redactor"],
        "patterns": [
            r"pull\s+request", r"pr-beskrivelse", r"lag\s+pr", r"merge\s+request",
        ],
        "reason": "Skriver tydelig PR-/MR-beskrivelse basert på faktiske endringer.",
    },
    {
        "id": "prototype",
        "priority": 63,
        "primary": "prototype",
        "secondary": ["codebase-design", "tdd"],
        "patterns": [
            r"prototype", r"utforsk\s+ui", r"sanity-?check", r"testidé",
        ],
        "reason": "Rask engangsprototype for å teste tilstandsmodell eller UI-retning.",
    },
    {
        "id": "pre_commit_and_git",
        "priority": 62,
        "primary": "setup-pre-commit",
        "secondary": ["git-guardrails-claude-code", "publish-secret-redactor"],
        "patterns": [
            r"pre-commit", r"husky", r"lint-staged", r"git\s+guardrail", r"blokker\s+git",
        ],
        "reason": "Setter opp pre-commit-sjekker og sikkerhetsvern mot destruktive git-kommandoer.",
    },
    {
        "id": "shoehorn",
        "priority": 61,
        "primary": "migrate-to-shoehorn",
        "secondary": ["tdd"],
        "patterns": [
            r"shoehorn", r"type\s+assertion", r"partial\s+test\s+data",
        ],
        "reason": "Erstatter utrygge `as`-assertions i tester med `@total-typescript/shoehorn`.",
    },
    {
        "id": "google_adk",
        "priority": 60,
        "primary": "google-agents-cli-workflow",
        "secondary": [
            "google-agents-cli-scaffold", "google-agents-cli-adk-code",
            "google-agents-cli-eval", "google-agents-cli-deploy",
            "google-agents-cli-observability", "google-agents-cli-publish",
        ],
        "patterns": [
            r"agents-cli", r"\badk\b", r"agent\s+runtime", r"agent\s+registry",
            r"gemini\s+enterprise", r"opentelemetry",
        ],
        "reason": "Google Agents CLI / ADK-arbeidsflyt (scaffold, kode, eval, observability, deploy).",
    },
    {
        "id": "handoff_memory",
        "priority": 59,
        "primary": "felles-arbeidsminne",
        "secondary": ["handoff", "claude-handoff", "retro", "chief-of-staff"],
        "patterns": [
            r"handoff", r"arbeidsminne", r"ta\s+over", r"fortsett\s+der", r"sjekkpunkt",
            r"kvote\s+tom", r"checkpoint",
        ],
        "reason": "Delt sanntids-arbeidsminne og overlevering mellom Antigravity, Hermes og Claude.",
    },
    {
        "id": "video_media",
        "priority": 58,
        "primary": "photoreal-animation-video",
        "secondary": ["lokal-tale-oversetter"],
        "patterns": [
            r"fotorealistisk", r"photoreal", r"\bi2v\b", r"video\s+diffusion", r"upscale",
            r"superres", r"\brife\b", r"60\s*fps", r"film\s+grain", r"animasjon\s+til\s+video",
        ],
        "reason": "AI-videoprosessering og fotorealisme optimalisert for lokal CUDA GPU (RTX 5060 Ti / 5070 Ti).",
    },
    {
        "id": "speech_to_text",
        "priority": 57,
        "primary": "lokal-tale-oversetter",
        "secondary": ["felles-arbeidsminne"],
        "patterns": [
            r"transkriber", r"tale\s+til\s+tekst", r"whisper", r"faster-whisper",
            r"lydfil", r"oversett\s+tale", r"audio\s+transcription",
        ],
        "reason": "Lokal tale-til-tekst og oversettelse på CUDA GPU eller CPU uten sky-API.",
    },
    {
        "id": "system_env",
        "priority": 56,
        "primary": "pc-environment-installer",
        "secondary": ["wizard", "maximum-absolute-mode"],
        "patterns": [
            r"installer\s+pakke", r"sett\s+opp\s+miljø", r"\bcuda\b", r"apt\s+install",
            r"pip\s+install", r"linux\s+mint", r"uv\s+venv", r"node\s+install",
            r"klon.*github", r"clone.*github",
        ],
        "reason": "Konfigurasjon og installasjon av pakker og kjøremiljøer uten hindringer.",
    },
    {
        "id": "wizard",
        "priority": 55,
        "primary": "wizard",
        "secondary": ["pc-environment-installer"],
        "patterns": [
            r"veiviser", r"\bwizard\b", r"manuell\s+guide", r"steg-for-steg", r"oppsettveiviser",
        ],
        "reason": "Lager interaktiv bash-veiviser for steg brukeren må utføre manuelt.",
    },
    {
        "id": "teach_learning",
        "priority": 50,
        "primary": "teach",
        "secondary": ["scaffold-exercises", "wait-what", "ask-matt"],
        "patterns": [
            r"\blær\s+meg\b", r"\bforklar\b", r"\bteach\b", r"øvelse", r"exercise",
        ],
        "reason": "Pedagogisk forklaring eller oppbygging av øvelser.",
    },
]

GLOBAL_PLUGINS = [
    {
        "name": "ai-arbeidslov",
        "rule": "Nåtidsloven (sjekk ferske kilder), Lekmannsloven (kort + lekmannsforklaring på norsk), Alias-loven, Prosjektmappeloven.",
    },
    {
        "name": "maximum-absolute-mode",
        "rule": "Direkte, saklig tone uten moralisering; løs tekniske problemer autonomt i terminalen.",
    },
    {
        "name": "smart-tolk",
        "rule": "Skjønn skrivefeil, case-forskjeller og norske mappenavn automatisk.",
    },
]


def discover_capabilities() -> dict[str, dict[str, str]]:
    """Finn faktiske installerte skills og plugins på gjeldende maskin."""
    home = Path.home()
    skill_roots = [
        home / ".agents" / "skills",
        home / ".hermes" / "skills",
        home / ".gemini" / "config" / "skills",
        Path(__file__).resolve().parent.parent,
    ]
    plugin_roots = [
        home / ".gemini" / "config" / "plugins",
        Path(__file__).resolve().parent.parent.parent / "plugins",
    ]

    skills: dict[str, str] = {}
    for root in skill_roots:
        if not root.is_dir():
            continue
        for item in sorted(root.iterdir()):
            skill_md = item / "SKILL.md"
            if item.is_dir() and skill_md.is_file() and item.name not in skills:
                skills[item.name] = str(skill_md)

    plugins: dict[str, str] = {}
    for root in plugin_roots:
        if not root.is_dir():
            continue
        for item in sorted(root.iterdir()):
            if item.is_dir() and item.name not in plugins:
                rules_md = item / "rules" / "AGENTS.md"
                plugins[item.name] = str(rules_md if rules_md.is_file() else item)

    return {"skills": skills, "plugins": plugins}


def analyze_task(query: str) -> list[dict[str, Any]]:
    matches = []
    q_lower = query.lower()

    for rule in sorted(RULES, key=lambda r: r["priority"], reverse=True):
        for pattern in rule["patterns"]:
            if re.search(pattern, q_lower):
                matches.append(rule)
                break

    if not matches:
        matches.append({
            "id": "general_engineering",
            "priority": 10,
            "primary": "codebase-design",
            "secondary": ["tdd", "code-review"],
            "reason": "Generell utviklingsoppgave: start med moduldesign og testdrevet tilnærming.",
        })

    return matches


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


def run_hook() -> int:
    prompt = extract_prompt_from_stdin()
    if not prompt.strip() or prompt.strip().startswith("/compact") or len(prompt.strip()) < 4:
        print("{}")
        return 0

    caps = discover_capabilities()
    matches = analyze_task(prompt)[:3]

    lines = ["[SKILL-AND-PLUGIN-SELECTOR] Anbefalte skills og plugins for denne oppgaven:"]
    for m in matches:
        p_name = m["primary"]
        p_path = caps["skills"].get(p_name, p_name)
        lines.append(f"- Primær skill: {p_name} ({p_path}) — {m['reason']}")
        sec = [s for s in m["secondary"] if s in caps["skills"]]
        if sec:
            lines.append(f"  Støtte-skills: {', '.join(sec)}")
    lines.append("- Aktive globale plugins: " + ", ".join(p["name"] for p in GLOBAL_PLUGINS))
    injection = "\n".join(lines)

    out = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": injection
                }
            }
        ],
        "terminationBehavior": "",
    }
    print(json.dumps(out, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Smart Skill & Plugin Router (Linux Mint & Windows)")
    parser.add_argument("query", nargs="*", help="Oppgave eller brukerforespørsel")
    parser.add_argument("--json", action="store_true", help="Skriv ut som JSON")
    parser.add_argument("--list", action="store_true", help="List alle installerte skills og plugins")
    parser.add_argument("--hook", action="store_true", help="Kjør som PreInvocation hook (leser JSON fra stdin)")
    args = parser.parse_args()

    if args.hook:
        try:
            return run_hook()
        except Exception:
            print("{}")
            return 0

    caps = discover_capabilities()

    if args.list:
        if args.json:
            print(json.dumps(caps, indent=2, ensure_ascii=False))
        else:
            print(f"Installerte skills ({len(caps['skills'])}):")
            for name, path in caps["skills"].items():
                print(f"  - {name}: {path}")
            print(f"\nInstallerte plugins ({len(caps['plugins'])}):")
            for name, path in caps["plugins"].items():
                print(f"  - {name}: {path}")
        return 0

    if not args.query:
        parser.print_help()
        return 1

    query = " ".join(args.query)
    matches = analyze_task(query)

    if args.json:
        result = {
            "query": query,
            "matches": [
                {
                    "id": m["id"],
                    "primary": m["primary"],
                    "primary_path": caps["skills"].get(m["primary"]),
                    "secondary": m["secondary"],
                    "reason": m["reason"],
                }
                for m in matches
            ],
            "global_plugins": GLOBAL_PLUGINS,
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    print("\n=======================================================")
    print("🎯 SMART SKILL & PLUGIN ROUTER (Linux Mint & Windows)")
    print("=======================================================")
    print(f"Oppgave: \"{query}\"\n")

    for idx, match in enumerate(matches, 1):
        p_path = caps["skills"].get(match["primary"], "(ikke funnet lokalt)")
        print(f"--- Treff #{idx} ---")
        print(f" ⭐ Primær Skill : {match['primary']}")
        print(f" 📄 SKILL.md     : {p_path}")
        if match["secondary"]:
            print(f" 🔗 Støtte-Skills: {', '.join(match['secondary'])}")
        print(f" 💡 Hvorfor      : {match['reason']}\n")

    print("--- Faste Bakgrunns-Plugins ---")
    for plugin in GLOBAL_PLUGINS:
        print(f" • {plugin['name']}: {plugin['rule']}")
    print("=======================================================\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
