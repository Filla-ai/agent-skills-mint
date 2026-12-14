#!/usr/bin/env bash
# ==============================================================================
# install.sh - Ett-klikks installasjon av Agent Skills & Plugins for Linux Mint
# Støtter Hermes (~/.hermes), Claude Code / agents-cli (~/.agents) og Antigravity/Gemini (~/.gemini)
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$SCRIPT_DIR/skills"
PLUGINS_SRC="$SCRIPT_DIR/plugins"

echo "=================================================================="
echo "🚀 INSTALLERER AGENT SKILLS & PLUGINS FOR LINUX MINT"
echo "=================================================================="

# 1. Opprett standardmapper
TARGET_AGENTS="$HOME/.agents/skills"
TARGET_HERMES="$HOME/.hermes/skills"
TARGET_GEMINI="$HOME/.gemini/config/skills"
TARGET_PLUGINS="$HOME/.gemini/config/plugins"
TARGET_CLAUDE="$HOME/.claude/skills"
LOCAL_BIN="$HOME/.local/bin"
DOCS_DIR="$HOME/Documents/AI-Arbeidsminne"
SMART_TOLK_DIR="$HOME/Documents/SmartTolk"
PROJECTS_DIR="$HOME/Arnes ai programmer"

mkdir -p \
    "$TARGET_AGENTS" \
    "$TARGET_HERMES" \
    "$TARGET_GEMINI" \
    "$TARGET_PLUGINS" \
    "$TARGET_CLAUDE" \
    "$LOCAL_BIN" \
    "$DOCS_DIR/arbeidsminne" \
    "$DOCS_DIR/docs" \
    "$DOCS_DIR/scripts" \
    "$SMART_TOLK_DIR" \
    "$PROJECTS_DIR"

echo "📁 Mapper klargjort:"
echo "   - Claude / agents-cli: $TARGET_AGENTS & $TARGET_CLAUDE"
echo "   - Hermes             : $TARGET_HERMES"
echo "   - Gemini / AGY       : $TARGET_GEMINI"
echo "   - Plugins            : $TARGET_PLUGINS"
echo "   - Verktøy/Shims      : $LOCAL_BIN"

# 2. Kopier skills uten nøsting
SKILL_COUNT=0
echo -e "\n📦 Installerer skills..."
for skill in "$SKILLS_SRC"/*; do
    if [ -d "$skill" ]; then
        skill_name="$(basename "$skill")"
        for dest in "$TARGET_AGENTS" "$TARGET_HERMES" "$TARGET_GEMINI" "$TARGET_CLAUDE"; do
            mkdir -p "$dest/$skill_name"
            cp -a "$skill/." "$dest/$skill_name/"
        done
        SKILL_COUNT=$((SKILL_COUNT + 1))
    fi
done
echo "   ✅ Installerte $SKILL_COUNT skills til alle 4 skill-målmapper."

# 3. Kopier plugins uten nøsting
PLUGIN_COUNT=0
if [ -d "$PLUGINS_SRC" ]; then
    echo -e "\n🔌 Installerer plugins..."
    for plugin in "$PLUGINS_SRC"/*; do
        if [ -d "$plugin" ]; then
            plugin_name="$(basename "$plugin")"
            mkdir -p "$TARGET_PLUGINS/$plugin_name"
            cp -a "$plugin/." "$TARGET_PLUGINS/$plugin_name/"
            PLUGIN_COUNT=$((PLUGIN_COUNT + 1))
        fi
    done
    echo "   ✅ Installerte $PLUGIN_COUNT plugins til $TARGET_PLUGINS."
fi

# 4. Kopier delte skript til ~/Documents/AI-Arbeidsminne/scripts
cp -f "$SKILLS_SRC/felles-arbeidsminne/scripts/arbeidsminne.py" "$DOCS_DIR/scripts/arbeidsminne.py"
cp -f "$PLUGINS_SRC/ai-arbeidslov/scripts/registrer_arbeid.py" "$DOCS_DIR/scripts/registrer_arbeid.py"

# 5. Gjør alle .sh og .py skript kjørbare
for dir in "$TARGET_AGENTS" "$TARGET_HERMES" "$TARGET_GEMINI" "$TARGET_CLAUDE" "$TARGET_PLUGINS" "$DOCS_DIR/scripts"; do
    find "$dir" -type f \( -name "*.sh" -o -name "*.py" \) -exec chmod +x {} +
done

# 6. Opprett hurtigkommandoer (shims) i ~/.local/bin
echo -e "\n⚡ Setter opp hurtigkommandoer i $LOCAL_BIN..."

cat << 'EOF' > "$LOCAL_BIN/route-skill"
#!/usr/bin/env bash
python3 "$HOME/.agents/skills/skill-and-plugin-selector/route_skill.py" "$@"
EOF
chmod +x "$LOCAL_BIN/route-skill"

cat << 'EOF' > "$LOCAL_BIN/scan-secrets"
#!/usr/bin/env bash
bash "$HOME/.agents/skills/publish-secret-redactor/scripts/linux_scan_secrets.sh" "$@"
EOF
chmod +x "$LOCAL_BIN/scan-secrets"

cat << 'EOF' > "$LOCAL_BIN/arbeidsminne"
#!/usr/bin/env bash
python3 "$HOME/Documents/AI-Arbeidsminne/scripts/arbeidsminne.py" "$@"
EOF
chmod +x "$LOCAL_BIN/arbeidsminne"

cat << 'EOF' > "$LOCAL_BIN/registrer-arbeid"
#!/usr/bin/env bash
python3 "$HOME/Documents/AI-Arbeidsminne/scripts/registrer_arbeid.py" "$@"
EOF
chmod +x "$LOCAL_BIN/registrer-arbeid"

cat << 'EOF' > "$LOCAL_BIN/smart-tolk"
#!/usr/bin/env bash
python3 "$HOME/.gemini/config/plugins/smart-tolk/scripts/smart_tolk.py" "$@"
EOF
chmod +x "$LOCAL_BIN/smart-tolk"

# 7. Konfigurer PreInvocation hooks i ~/.gemini/config/hooks.json (trygg fletting)
HOOKS_JSON="$HOME/.gemini/config/hooks.json"
if command -v python3 >/dev/null 2>&1; then
    python3 - "$HOOKS_JSON" << 'PYEOF'
import json, sys
from pathlib import Path

hooks_path = Path(sys.argv[1])
cfg = {}
if hooks_path.exists():
    try:
        raw = hooks_path.read_text(encoding="utf-8").strip()
        if raw:
            cfg = json.loads(raw)
    except Exception:
        cfg = {}
if not isinstance(cfg, dict):
    cfg = {}

cfg["smart-tolk"] = {
    "PreInvocation": [
        {
            "type": "command",
            "command": 'python3 "$HOME/.gemini/config/plugins/smart-tolk/scripts/smart_tolk.py" --hook',
            "timeout": 5
        }
    ]
}
cfg["skill-selector"] = {
    "PreInvocation": [
        {
            "type": "command",
            "command": 'python3 "$HOME/.agents/skills/skill-and-plugin-selector/route_skill.py" --hook',
            "timeout": 5
        }
    ]
}

hooks_path.parent.mkdir(parents=True, exist_ok=True)
hooks_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("   ✅ Oppdaterte hooks.json med smart-tolk og skill-selector.")
PYEOF
fi

# 8. Synkroniser delte regler til Hermes og Claude (hvis de bruker global AGENTS.md)
HERMES_AGENTS="$HOME/.hermes/AGENTS.md"
{
    echo "# Felles Agent-Regler (Auto-generert av agent-skills-mint)"
    echo ""
    cat "$PLUGINS_SRC/maximum-absolute-mode/rules/AGENTS.md"
    echo -e "\n---\n"
    cat "$PLUGINS_SRC/ai-arbeidslov/rules/AGENTS.md"
    echo -e "\n---\n"
    cat "$PLUGINS_SRC/smart-tolk/rules/AGENTS.md"
} > "$HERMES_AGENTS"
echo "   ✅ Skrev samlet regelsett til $HERMES_AGENTS"

# 9. Legg ~/.local/bin i PATH i ~/.bashrc hvis ikke allerede der
if [ -f "$HOME/.bashrc" ] && ! grep -q '\.local/bin' "$HOME/.bashrc"; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
    echo "   ✅ La til ~/.local/bin i ~/.bashrc"
fi

# 10. Verifisering
echo -e "\n🔍 Kjører verifikasjonstest..."
if command -v python3 >/dev/null 2>&1; then
    python3 "$SCRIPT_DIR/verify_installation.py"
else
    echo "⚠️  python3 ikke funnet i PATH – installer med: sudo apt install python3"
fi

echo -e "\n=================================================================="
echo "🎉 INSTALLASJON FULLFØRT PÅ LINUX MINT!"
echo "=================================================================="
echo "Kjør 'source ~/.bashrc' (eller åpne ny terminal) og test:"
echo "  route-skill \"jeg har en bug jeg må feilsøke\""
echo "  route-skill --list"
echo "  scan-secrets --path ."
echo "  smart-tolk list"
echo "=================================================================="
