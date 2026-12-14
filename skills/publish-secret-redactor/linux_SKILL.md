---
name: linux-publish-secret-redactor
platform: linux-mint-hermes
description: >-
  [VERSJON: LINUX MINT / HERMES] Obligatorisk sikkerhets- og sensureringssjekk før publisering
  til GitHub, nettsider, GitHub Pages, Gists eller deling av kode/konfig/logger på Linux Mint
  med Hermes og Bash/Python3-skanneren linux_scan_secrets.sh.
---

> **MERKING / VERSJON:** `LINUX MINT + HERMES`  
> **Skall:** Bash + Python 3 (standard på Linux Mint)  
> **Skanner:** `${SECRET_SCANNER_BIN:-$HOME/.hermes/skills/publish-secret-redactor/scripts/linux_scan_secrets.sh}`

# Publish Secret Redactor – Linux Mint / Hermes Edition

Sørger for at **ingen** API-nøkler, passord, tokens, private nøkler eller personlige innloggingsdetaljer blir publisert til GitHub eller internett fra Linux Mint / Hermes.

## Obligatorisk arbeidsflyt (Hard Pre-Publish Gate)

### 1. Skann filene før publisering
```bash
SCANNER="${SECRET_SCANNER_BIN:-$HOME/.hermes/skills/publish-secret-redactor/scripts/linux_scan_secrets.sh}"

# Skann en hel mappe eller enkeltfil
bash "$SCANNER" --path "<sti-til-mappe-eller-fil>"

# Eller skann kun staged filer i et Git-repo
bash "$SCANNER" --path "<sti-til-repo>" --git-staged
```

### 2. Tolk resultatet
- **Exit code `0`:** Rent – publisering kan fortsette.
- **Exit code `1`:** Funn – **STOPP publiseringen umiddelbart!**

### 3. Sensurer eller ekskluder
- **Hardkodede nøkler/passord:** Bytt til miljøvariabler eller kjør med `--redact`:
  ```bash
  bash "$SCANNER" --path "<fil>" --redact
  ```
- **Sensitive filer (`.env`, `github-config.json`, `*.pem`, `*.key`, `credentials.json`, `secrets.json`, `id_rsa`):** Legg i `.gitignore` og kjør `git reset HEAD <fil>` / `git rm --cached <fil>`.

### 4. Verifiser på nytt
Kjør `linux_scan_secrets.sh` igjen uten `--redact` og bekreft **exit code `0`** før `git commit`, `git push`, `gh` eller annen publisering.

## Regler
- Skriv **aldri** rå hemmeligheter i chat, terminal, commit-meldinger eller dokumentasjon – bruk alltid maskert form (`sk-p...****`) eller plassholdere.
- Skanneren dekker OpenAI, Anthropic, Google/Gemini, GitHub, AWS, HuggingFace, Stripe, Slack, Discord, Telegram, JWT, `Authorization: Bearer/Basic`, database-/HTTP-URL-er med `user:pass@host`, hardkodede passord/nøkler og sensitive filnavn.
