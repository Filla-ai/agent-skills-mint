# Agent Skills Suite for Linux Mint & Windows 🐧🪟

> Komplett samling av **54 agent-skills** (inkludert Matt Pococks engineering-skills og Arnes spesialiserte verktøy), **3 plugins** (`ai-arbeidslov`, `maximum-absolute-mode`, `smart-tolk`), samt en helt ny **smart skill- og plugin-velger** (`skill-and-plugin-selector`).
> 
> Optimalisert for **Linux Mint** (Hermes, Claude Code, Bash, RTX 5060 Ti) og **Windows 11** (Antigravity, RTX 5070 Ti).

---

## ⚡ Rask oppstart på Linux Mint

Kjør følgende tre kommandoer i terminalen på din Linux Mint-maskin:

```bash
git clone https://github.com/Filla-ai/agent-skills-mint.git
cd agent-skills-mint
chmod +x install.sh
./install.sh
```

Dette gjør følgende automatisk:
1. Klargjør mappestrukturer for Claude Code / `agents-cli` (`~/.agents/skills`), Hermes (`~/.hermes/skills`) og Gemini/Antigravity (`~/.gemini/config/skills`).
2. Kopierer og konfigurerer alle 54 skills og 3 plugins.
3. Gjør alle shell- og python-skript kjørbare (`chmod +x`).
4. Installerer globale CLI-snarveier i `~/.local/bin`:
   - `route-skill`: Smart analyse og ruting av hvilken skill/plugin som bør velges.
   - `scan-secrets`: Obligatorisk sikkerhetsskanner før `git push` eller publisering.
   - `arbeidsminne`: Sanntids oppgave-handoff og delt agentminne.
   - `registrer-arbeid`: Registrering av nye verktøy/koder i tråd med AI-Arbeidslov.
   - `smart-tolk`: Alias- og intensjonstolkning.
5. Kjører automatisk integritetstest (`verify_installation.py`).

---

## 🎯 Nyhet: `skill-and-plugin-selector`

Er du usikker på hvilken skill du bør bruke, eller vil du at agenten skal velge riktig verktøy automatisk?

Bruk den medfølgende rute-motoren direkte:

```bash
route-skill "jeg har en mystisk feil i koden som gjør at serveren krasjer"
```

**Resultat:**
- ⭐ **Primær Skill:** `diagnosing-bugs`
- 🔗 **Støtte-Skills:** `tdd`, `code-review`
- 💡 **Hvorfor:** Isoler rotårsaken vitenskapelig før kode endres, og legg til en reproduserende test.

```bash
route-skill "jeg skal gjøre en git push av endringene mine til github"
```

**Resultat:**
- ⭐ **Primær Skill:** `publish-secret-redactor` (OBLIGATORISK SIKKERHETSPORT)
- 🔗 **Støtte-Skills:** `pr`, `git-guardrails-claude-code`

---

## 📚 Oversikt over ferdigheter (54 Skills)

### 🛠️ Matt Pocock Engineering Skills
- **`tdd`**: Testdrevet utvikling (rød-grønn-refaktorer).
- **`diagnosing-bugs`**: Vitenskapelig feilsøking og isolering av rotårsak.
- **`code-review`**: Multi-agent tosidig kodevurdering (Standarder vs Spesifikasjon).
- **`codebase-design`**: Dype moduler, informasjonskapsling og robuste grensesnitt.
- **`domain-modeling`**: Domenebegreper, `GLOSSARY.md` og ADR-arkitektur.
- **`prototype`**: Raske prototyper og UI-utforskning før endelig implementering.
- **`research`**: Strukturert undersøkelse basert på primærkilder.
- **`perfect-docs`**: Gjennomarbeidet dokumentasjon med verifiserte kodeeksempler.
- **`pr`**: Skriving av konsise og dekkende pull request-sammendrag.
- **`scaffold-exercises`**: Mal- og oppgavestrukturering.
- **`setup-pre-commit`**: Husky og lint-staged for git-hygiene.
- **`migrate-to-shoehorn`**: Erstatt utrygge `as`-type assertions med `@total-typescript/shoehorn`.
- **`wizard`**: Interaktive bash-veivisere for manuelle menneskelige steg.
- **`writing-for-agents`**: Retningslinjer for utforming av `SKILL.md`, `AGENTS.md` og `CLAUDE.md`.
- **`grilling` / `grill-me`**: Nådeløs stresstesting av ideer, arkitektur og planer.
- **`to-spec` / `to-tickets` / `triage`**: Spesifikasjons-, oppgave- og triagerings-pipeline.
- **`software-factory` / `implement` / `implement-spec`**: Systematisk kodeproduksjon.
- **`wayfinder`**: Navigering og orientering i store kodebaser.
- **`wait-what` / `ask-matt` / `teach` / `loop-me` / `chief-of-staff`**: Matt Pococks veiledere.

### 🤖 Google Agents CLI Skills
- `google-agents-cli-adk-code`: ADK-agentkode (Python, TS, Go m.fl.).
- `google-agents-cli-deploy`: Distribusjon til Agent Runtime, Cloud Run eller GKE.
- `google-agents-cli-eval`: Evaluering, LLM-dommere og målinger.
- `google-agents-cli-observability`: OpenTelemetry-sporing, tokens og logger.
- `google-agents-cli-publish`: Publisering i Agent Registry og Gemini Enterprise.
- `google-agents-cli-scaffold`: Maler og stillas for agent-prosjekter.
- `google-agents-cli-workflow`: Bygging og planlegging av nye agenter.

### 🛡️ System, Sikkerhet & Media Skills
- **`skill-and-plugin-selector`**: Den nye automatiske beslutnings- og rutingsmotoren.
- **`publish-secret-redactor`**: Obligatorisk sikkerhetsport som skanner og blokkerer API-nøkler, passord og tokens før publisering til GitHub.
- **`felles-arbeidsminne`**: Handoff og oppgavetilstand på tvers av Antigravity og Hermes.
- **`photoreal-animation-video`**: AI-bilde-til-video og fotorealisme optimalisert for NVIDIA CUDA (RTX 5060 Ti / RTX 5070 Ti).
- **`lokal-tale-oversetter`**: faster-whisper lokal tale-til-tekst og oversettelse på GPU/CPU.
- **`pc-environment-installer`**: Oppsett og isolering av pakker (apt, pip, uv, cuda, git) uten problemer.
- **`code-reengineer-or-safe`**: Statisk kodevurdering (trygg å beholde vs bør reengineres).

---

## 🔌 Globale Plugins

1. **`ai-arbeidslov`**: De fire faste lovene:
   - **Nåtidsloven:** Sjekk alltid ferske kilder i nåtid fremfor å stole blindt på modellvekter.
   - **Lekmannsloven:** Kort oppsummering + lettfattelig lekmannsforklaring på vanlig norsk.
   - **Alias- og Minneloven:** Registrer kort alias og kodeord i tekstfil og felles minne.
   - **Prosjektmappeloven:** Ryddig prosjektmappe for alle nye programmer.
2. **`maximum-absolute-mode`**: Direkte, saklig og autonom problemløsning uten moralisering eller pekeleker.
3. **`smart-tolk`**: Automatisk tolkning av skrivefeil, systemstier og kallenavn.

---

## 🔒 Sikkerhet før GitHub Push

Før du gjør endringer og publiserer:

```bash
scan-secrets --path .
```

Eller via Python:

```bash
python3 skills/skill-and-plugin-selector/route_skill.py "skal pushe til github"
```
