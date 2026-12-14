---
name: felles-arbeidsminne
description: >-
  Felles sanntids-arbeidsminne og oppgave-handoff mellom Antigravity, Hermes, Claude Code og andre AI-agenter.
  Støtter sømløs overføring mellom Windows 11 og Linux Mint. Bruk denne skillen ved flertrinnsoppgaver
  for å lagre sjekkpunkter underveis (slik at en annen agent kan ta over hvis API-kvoten går tom), og når
  brukeren ber deg fortsette der en annen agent slapp.
---

# Felles Arbeidsminne (`felles-arbeidsminne`)

Dette systemet sørger for at **Antigravity**, **Hermes**, **Claude Code** og andre AI-agenter deler det samme arbeidsminnet i sanntid på tvers av Windows 11 og Linux Mint.

## Filer og plassering
- **Linux Mint:** `~/Documents/AI-Arbeidsminne/arbeidsminne/HANDOFF.md` og `state.json`
- **Windows 11:** `C:\Users\Arne\Documents\AI-Arbeidsminne\arbeidsminne\HANDOFF.md` og `state.json`
- **CLI-verktøy:** `scripts/arbeidsminne.py` (eller installert i PATH)

> **Viktig:** Skriv aldri API-nøkler, passord eller tokens inn i arbeidsminnet.

## 1. Fortsett der en annen agent slapp
Les alltid `HANDOFF.md` først (eller kjør `python3 scripts/arbeidsminne.py status`). Ta utgangspunkt i:
- **Mål**
- **Fullførte steg**
- **Nåværende steg**
- **Neste steg**
- **Endrede / relevante filer**

## 2. Når du starter en større oppgave
Registrer oppgaven med én gang:
```bash
# På Linux Mint (Hermes / Claude Code):
python3 scripts/arbeidsminne.py start \
  --agent "hermes" \
  --goal "<kort beskrivelse av målet>" \
  --cwd "$(pwd)" \
  --step "<første steg>"

# På Windows (Antigravity):
python scripts/arbeidsminne.py start --agent "antigravity" --goal "<mål>" --step "<første steg>"
```

## 3. Underveis i arbeidet (inkrementelle sjekkpunkter)
Oppdater etter hvert viktige steg:
```bash
python3 scripts/arbeidsminne.py checkpoint \
  --agent "hermes" \
  --done "<steg som ble ferdig>" \
  --step "<nåværende steg>" \
  --next "<neste steg>" \
  --file "<filsti>" \
  --note "<kort statusnotat>"
```

## 4. Når oppgaven er helt ferdig
```bash
python3 scripts/arbeidsminne.py finish \
  --agent "hermes" \
  --note "<kort oppsummering>"
```
