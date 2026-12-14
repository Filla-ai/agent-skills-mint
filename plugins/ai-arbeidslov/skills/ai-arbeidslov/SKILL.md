---
name: ai-arbeidslov
description: >-
  Registrer nye programmer, funksjoner, skills eller plugins med kort oppsummering,
  lekmannsforklaring av kode og et kort alias/passord-alias i tekstfilen alias-katalog.txt,
  GitHub Pages-nettsiden og felles minne på tvers av Antigravity, Hermes og Claude Code.
  Støtter både Linux Mint og Windows 11.
---

# AI-Arbeidslov (Skill & Arbeidsflyt)

Denne skillen håndhever og automatiserer Arnes faste arbeidsmåte på tvers av alle AI-arkitekturer og operativsystemer (Linux Mint og Windows 11).

## Steg ved ferdigstillelse av kode, program, egenskap, skill eller plugin

1. **Verifiser mot nåtiden (Nåtidsloven):**
   Sørg for at ingenting i løsningen eller svaret bygger på foreldede antagelser fra modellvekter – sjekk faktiske filer, kommandoer og nett ved behov.

2. **Registrer alias, passord-alias og forklaringer:**
   - **Linux Mint (Bash / Hermes / Claude Code):**
     ```bash
     registrer-arbeid \
       --alias "<kort-alias>" \
       --kodeord "<minneverdig-kodeord>" \
       --tittel "<Tittel på det som ble laget>" \
       --type "<Program|Skill|Plugin|Script|Egenskap>" \
       --sti "<Absolutt sti til hovedmappen/filen>" \
       --kort "<1-2 setninger i kort ordelag>" \
       --lekmann "<Ordentlig forklaring på vanlig norsk uten fagsjargong>"
     ```
     *(Alternativt: `python3 "$HOME/.gemini/config/plugins/ai-arbeidslov/scripts/registrer_arbeid.py" ...`)*

   - **Windows 11 (PowerShell):**
     ```powershell
     powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Arne\Documents\AI-Arbeidsminne\scripts\registrer-arbeid.ps1" `
       -Alias "<kort-alias>" `
       -Kodeord "<minneverdig-kodeord>" `
       -Tittel "<Tittel på det som ble laget>" `
       -Type "<Program|Skill|Plugin|Script|Egenskap>" `
       -Sti "<Absolutt sti til hovedmappen/filen>" `
       -KortForklaring "<1-2 setninger i kort ordelag>" `
       -LekmannsForklaring "<Ordentlig forklaring på vanlig norsk uten fagsjargong>"
     ```

3. **Presenter tydelig for brukeren:**
   - Oppgi **Alias** og **Passord-alias (kodeord)**.
   - Gi **Kort oppsummert** (1–3 setninger).
   - Gi **Forklart for en lekmann** (hvordan koden faktisk fungerer i praksis, forklart uten uforklart fagsjargong).
