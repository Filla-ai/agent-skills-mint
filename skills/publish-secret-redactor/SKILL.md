---
name: publish-secret-redactor
description: >-
  Obligatorisk sikkerhets- og sensureringssjekk før publisering til GitHub, nettsider,
  GitHub Pages, Gists, offentlige API-er eller deling av kode, logger og konfigurasjon på nettet.
  Støtter både Windows 11 (Antigravity + PowerShell) og Linux Mint (Hermes + Bash/Python 3).
  Oppdager og blokkerer API-nøkler, passord, tokens, private nøkler, database-URL-er, cookies og
  innloggingsdetaljer. Aktiver ALLTID før git commit/push, GitHub API-opplasting, deploy eller
  offentlig publisering.
---

# Publish Secret Redactor (`publish-secret-redactor`)

Sørger for at **ingen** API-nøkler, passord, tokens, private nøkler eller personlige innloggingsdetaljer noen gang blir publisert til GitHub eller internett.

## Profiler (Velg etter OS / Runtime)
- **Profil A – Windows 11 + Antigravity (Arne):** Bruker `scripts\scan-secrets.ps1` (se også frittstående [windows_SKILL.md](./windows_SKILL.md)).
- **Profil B – Linux Mint + Hermes:** Bruker `scripts/linux_scan_secrets.sh` (se også frittstående [linux_SKILL.md](./linux_SKILL.md)).

## Når denne skillen SKAL aktiveres

Aktiver og kjør denne skillen **hver eneste gang** før du:
- Kjører `git commit`, `git push`, `gh pr create`, `gh gist create` eller laster opp filer via GitHub API (inkludert `synk-github.ps1` / GitHub Pages).
- Publiserer kode, konfigurasjon, nettsider, dokumentasjon, logger eller skript på nettet.
- Eksporterer eller deler filer som kan inneholde lokale innloggingsdetaljer eller nøkler.

## Obligatorisk arbeidsflyt (Hard Pre-Publish Gate)

### Steg 1: Skann filene før publisering

**Windows 11 / PowerShell (Profil A):**
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Arne\.gemini\config\skills\publish-secret-redactor\scripts\scan-secrets.ps1" -Path "<sti-til-mappe-eller-fil>"
# Kun staged Git-filer:
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Arne\.gemini\config\skills\publish-secret-redactor\scripts\scan-secrets.ps1" -Path "<sti-til-repo>" -GitStaged
```

**Linux Mint / Hermes / Bash (Profil B):**
```bash
SCANNER="${SECRET_SCANNER_BIN:-$HOME/.hermes/skills/publish-secret-redactor/scripts/linux_scan_secrets.sh}"
bash "$SCANNER" --path "<sti-til-mappe-eller-fil>"
# Kun staged Git-filer:
bash "$SCANNER" --path "<sti-til-repo>" --git-staged
```

### Steg 2: Tolk resultatet (Hard Stop ved funn)
- **Exit code `0`:** Ingen hemmeligheter eller blokkerte konfigurasjonsfiler funnet. Du kan gå videre med publiseringen.
- **Exit code `1`:** Hemmeligheter eller sensitive filer ble funnet. **STOPP publiseringen umiddelbart!**

### Steg 3: Sensurer eller ekskluder funnene
1. **Hardkodede nøkler/passord i kode, HTML, Markdown eller konfig:**
   - Erstatt hemmeligheten med miljøvariabel eller plassholder (`<DIN_API_NOKKEL>`, `<PASSORD_SENSURERT>`).
   - Automatisk sensurering av dokumentasjon/eksempelfiler:
     - Windows: `scan-secrets.ps1 -Path "<fil>" -Redact`
     - Linux: `bash "$SCANNER" --path "<fil>" --redact`
2. **Sensitive filer (`.env`, `github-config.json`, `*.pem`, `*.key`, `credentials.json`, `secrets.json`, `id_rsa` osv.):**
   - Legg filen/mønsteret inn i `.gitignore` og fjern fra staging (`git reset HEAD <fil>` / `git rm --cached <fil>`).

### Steg 4: Verifiser på nytt før publisering
Kjør skanneren på nytt uten redact-flagget og bekreft **exit code `0`** før publiseringen gjennomføres.

## Strenge regler for håndtering av hemmeligheter
- **Ingen lekkasje i chat eller logger:** Skriv **aldri** ut rå API-nøkler, passord eller tokens i chat-svar, commit-meldinger, PR-beskrivelser eller terminalutskrift. Vis kun maskert form (f.eks. `sk-p...****`, `ghp_...****`).
- **Sjekk også genererte filer:** Skann også genererte filer som `docs/index.html`, bygde bundles og eksportfiler.
