---
name: windows-publish-secret-redactor
platform: windows-11-antigravity
description: >-
  [VERSJON: WINDOWS 11 / ANTIGRAVITY – ARNE] Obligatorisk sikkerhets- og sensureringssjekk
  før publisering til GitHub, nettsider, GitHub Pages, Gists eller deling av kode/konfig/logger
  på Windows 11 med PowerShell-skanneren scan-secrets.ps1.
---

> **MERKING / VERSJON:** `WINDOWS 11 + ANTIGRAVITY (ARNE)`  
> **Skall:** PowerShell 5.1+  
> **Skanner:** `C:\Users\Arne\.gemini\config\skills\publish-secret-redactor\scripts\scan-secrets.ps1`

# Publish Secret Redactor – Windows 11 / Antigravity Edition

Sørger for at **ingen** API-nøkler, passord, tokens, private nøkler eller personlige innloggingsdetaljer blir publisert til GitHub eller internett fra Windows.

## Obligatorisk arbeidsflyt (Hard Pre-Publish Gate)

### 1. Skann filene før publisering
```powershell
# Skann en hel mappe eller enkeltfil
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Arne\.gemini\config\skills\publish-secret-redactor\scripts\scan-secrets.ps1" -Path "<sti-til-mappe-eller-fil>"

# Eller skann kun staged filer i et Git-repo
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Arne\.gemini\config\skills\publish-secret-redactor\scripts\scan-secrets.ps1" -Path "<sti-til-repo>" -GitStaged
```

### 2. Tolk resultatet
- **Exit code `0`:** Rent – publisering kan fortsette.
- **Exit code `1`:** Funn – **STOPP publiseringen umiddelbart!**

### 3. Sensurer eller ekskluder
- **Hardkodede nøkler/passord:** Bytt til miljøvariabler eller kjør med `-Redact`:
  ```powershell
  powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Arne\.gemini\config\skills\publish-secret-redactor\scripts\scan-secrets.ps1" -Path "<fil>" -Redact
  ```
- **Sensitive filer (`.env`, `github-config.json`, `*.pem`, `*.key`, `credentials.json`, `secrets.json`, `id_rsa`):** Legg i `.gitignore` og kjør `git reset HEAD <fil>` / `git rm --cached <fil>`.

### 4. Verifiser på nytt
Kjør `scan-secrets.ps1` igjen uten `-Redact` og bekreft **exit code `0`** før `git commit`, `git push`, `synk-github.ps1` eller publisering.

## Regler
- Skriv **aldri** rå hemmeligheter i chat, terminal, commit-meldinger eller dokumentasjon – bruk alltid maskert form (`sk-p...****`) eller plassholdere.
