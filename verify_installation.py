#!/usr/bin/env python3
"""
verify_installation.py - Verifiserer alle skills, plugins og verktøy for Linux Mint og Windows.
Sjekker SKILL.md, YAML-frontmatter, Python-syntaks og at ingen shell-skript har CRLF-linjeskift.
"""

import sys
from pathlib import Path


def main() -> int:
    repo_root = Path(__file__).resolve().parent
    skills_dir = repo_root / "skills"
    plugins_dir = repo_root / "plugins"

    errors: list[str] = []
    warnings: list[str] = []
    skills_count = 0
    plugins_count = 0

    print("=======================================================")
    print("🔍 VERIFISERING AV AGENT-SKILLS FOR LINUX MINT / HERMES")
    print("=======================================================\n")

    if not skills_dir.exists():
        print(f"❌ Feil: skills-mappen finnes ikke: {skills_dir}")
        return 1

    # 1. Sjekk alle skills
    for skill_path in sorted(skills_dir.iterdir()):
        if not skill_path.is_dir():
            continue
        skills_count += 1
        skill_md = skill_path / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"Mangler SKILL.md i {skill_path.name}")
            continue

        try:
            content = skill_md.read_text(encoding="utf-8")
            if not content.startswith("---"):
                warnings.append(f"{skill_path.name}/SKILL.md mangler åpning '---' for frontmatter")
            elif "name:" not in content or "description:" not in content:
                warnings.append(f"{skill_path.name}/SKILL.md mangler 'name' eller 'description' i frontmatter")
        except Exception as e:
            errors.append(f"Kunne ikke lese {skill_path.name}/SKILL.md: {e}")

    # 2. Sjekk plugins
    if plugins_dir.exists():
        for plugin_path in sorted(plugins_dir.iterdir()):
            if not plugin_path.is_dir():
                continue
            plugins_count += 1
            rules = plugin_path / "rules" / "AGENTS.md"
            if not rules.exists():
                warnings.append(f"Plugin {plugin_path.name} mangler rules/AGENTS.md")

    # 3. Sjekk nøkkelskript
    key_scripts = [
        skills_dir / "skill-and-plugin-selector" / "route_skill.py",
        skills_dir / "publish-secret-redactor" / "scripts" / "linux_scan_secrets.sh",
        skills_dir / "felles-arbeidsminne" / "scripts" / "arbeidsminne.py",
        skills_dir / "lokal-tale-oversetter" / "scripts" / "tale_oversetter.py",
        plugins_dir / "ai-arbeidslov" / "scripts" / "registrer_arbeid.py",
        plugins_dir / "smart-tolk" / "scripts" / "smart_tolk.py",
        repo_root / "install.sh",
    ]

    for script in key_scripts:
        if not script.exists():
            errors.append(f"Nøkkelskript mangler: {script.relative_to(repo_root)}")
        else:
            if script.suffix == ".py":
                try:
                    compile(script.read_text(encoding="utf-8"), str(script), "exec")
                except SyntaxError as se:
                    errors.append(f"Syntaksfeil i {script.name}: {se}")

    # 4. Sjekk at ingen .sh-filer har CRLF (som knekker bash på Linux Mint)
    for sh_file in repo_root.rglob("*.sh"):
        if b"\r\n" in sh_file.read_bytes():
            errors.append(f"CRLF-linjeskift funnet i Linux-skript: {sh_file.relative_to(repo_root)}")

    print("📊 Oppsummering:")
    print(f" - Totalt antall funnede skills : {skills_count}")
    print(f" - Totalt antall funnede plugins: {plugins_count}")
    print(f" - Verifiserte nøkkelskript     : {len(key_scripts)}")

    if warnings:
        print(f"\n⚠️  Advarsler ({len(warnings)}):")
        for w in warnings[:10]:
            print(f"  • {w}")

    if errors:
        print(f"\n❌ Feil funnet ({len(errors)}):")
        for e in errors:
            print(f"  • {e}")
        print("\nKonklusjon: Verifisering FEILET.")
        return 1

    print(f"\n✅ Alle {skills_count} skills og {plugins_count} plugins er klare og gyldige!")
    print("Klar for installasjon på Linux Mint.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
