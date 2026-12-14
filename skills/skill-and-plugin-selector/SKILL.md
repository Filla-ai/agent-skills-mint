---
name: skill-and-plugin-selector
description: >-
  Analyserer automatisk brukerens oppgave eller problem og velger/ruter til nøyaktig riktig skill,
  plugin og verktøy. Forhindrer feilvalg, hallusinasjoner og sikrer at spesialiserte egenskaper
  (TDD, bug-diagnose, code-review, hemmelighetssensur, media og arkitektur) aktiveres presist.
  Støtter Antigravity, Claude Code, Hermes og Linux Mint.
---

# Skill & Plugin Selector (`skill-and-plugin-selector`)

Når en AI-agent (Antigravity, Claude Code, Hermes eller andre) mottar en oppgave, er det avgjørende å velge **riktig verktøy, skill og plugin** med én gang. Denne skillen fungerer som agentens automatiske «hjerne» for ferdighetsruting.

## Hurtigvalg – Beslutningsmatrise (Quick Reference)

| Brukerens oppgave / Hensikt | Primær Skill | Støttende Skills / Plugins | Hvorfor |
| :--- | :--- | :--- | :--- |
| **Før commit, push eller publisering til nett** | `publish-secret-redactor` | `pr`, `git-guardrails-claude-code`, `code-review` | **OBLIGATORISK SIKKERHETSPORT:** Blokkerer tokens, passord og nøkler |
| **Sette opp Matt Pocock-skills i et repo** | `setup-matt-pocock-skills` | `skill-and-plugin-selector`, `writing-for-agents` | Konfigurerer issue tracker, triage-labels og domenedokumentasjon |
| **Fikse en feil, bug, krasj eller unntak** | `diagnosing-bugs` | `tdd`, `code-review` | Isolerer rotårsaken vitenskapelig før kode endres; legger til test |
| **Bygge ny funksjon / feature i kode** | `tdd` | `codebase-design`, `code-review`, `implement` | Sikrer test-drevet utvikling (rød-grønn-refaktorer), ingen regresjoner |
| **Gjennomgå kode, PR eller endringer** | `code-review` | `code-reengineer-or-safe`, `pr` | Kjører tosidig analyse: Standarder (kodestil) og Spesifikasjon (krav) |
| **Vurdere om kode er trygg vs må omskrives** | `code-reengineer-or-safe` | `code-review`, `diagnosing-bugs` | Gir objektiv score: Trygg å bruke vs Bør reengineres |
| **Arkitektur, moduldesign og abstraksjoner** | `codebase-design` | `improve-codebase-architecture`, `setup-ts-deep-modules`, `domain-modeling` | Dype moduler, ren informasjonskapsling og modulære grensesnitt |
| **Spesifikasjon og arbeidsoppgaver** | `to-spec` | `to-tickets`, `to-questionnaire`, `software-factory`, `implement-spec` | Gjør vage ideer om til klare krav og konkrete oppgaver |
| **Triagere saker eller issues** | `triage` | `to-tickets`, `setup-matt-pocock-skills` | Merker og kategoriserer saker (`needs-triage`, `ready-for-agent` osv.) |
| **Stress-teste idé, plan eller arkitektur** | `grilling` | `grill-me`, `grill-with-docs`, `codebase-design` | Utfordrer forutsetninger og finner svakheter før implementering |
| **Domenebegreper, fagspråk, ADR-er** | `domain-modeling` | `perfect-docs`, `writing-for-agents` | Lager `GLOSSARY.md` og Architecture Decision Records |
| **Undersøke dokumentasjon, API-er, kodebase** | `research` | `wayfinder`, `wait-what`, `domain-modeling` | Innhenter fakta fra primærkilder uten å gjette |
| **Skrive eller oppdatere dokumentasjon** | `perfect-docs` | `writing-for-agents`, `writing-beats`, `writing-fragments`, `writing-shape` | Verifiserer kodeeksempler mot faktisk kode og sikrer struktur |
| **Skrive nye skills, AGENTS.md eller regler** | `writing-for-agents` | `skill-and-plugin-selector`, `setup-matt-pocock-skills` | Følger standarden for agent-dokumentasjon og instruksjonsdesign |
| **Generere PR-/MR-beskrivelse** | `pr` | `code-review`, `publish-secret-redactor` | Skriver konsise og informative pull request-sammendrag |
| **Lage rask prototype / UI-utforskning** | `prototype` | `codebase-design`, `tdd` | Test idéer eller grensesnitt før full implementering |
| **Pre-commit hooks og Git-sikkerhetsnett** | `setup-pre-commit` | `git-guardrails-claude-code`, `publish-secret-redactor` | Husky, lint-staged og blokkering av destruktive git-kommandoer |
| **Mocke TypeScript-testdata trygt** | `migrate-to-shoehorn` | `tdd` | Erstatter utrygge `as`-type assertions med `@total-typescript/shoehorn` |
| **Google Agents CLI / ADK-agenter** | `google-agents-cli-workflow` | `google-agents-cli-scaffold`, `adk-code`, `eval`, `deploy`, `observability`, `publish` | Komplett livssyklus for ADK- og Google-agenter |
| **Oppgave-handoff og delt agentminne** | `felles-arbeidsminne` | `handoff`, `claude-handoff`, `retro`, `chief-of-staff` | Lagrer tilstand ved flertrinns-oppgaver mellom agenter |
| **Fotorealisme / AI-bilde-til-video** | `photoreal-animation-video` | `lokal-tale-oversetter` | Optimalisert for RTX 5060 Ti 16GB (Linux Mint) / RTX 5070 Ti (Win) |
| **Lokal tale-til-tekst / transkribering** | `lokal-tale-oversetter` | `felles-arbeidsminne` | `faster-whisper` på CUDA GPU eller CPU uten sky-API |
| **Installere verktøy / pakker på PC/Linux** | `pc-environment-installer` | `wizard`, `maximum-absolute-mode` | `apt`, `uv`, `git`, `CUDA`, `winget` uten hindringer |
| **Kjøre manuell / guidet oppsettveiviser** | `wizard` | `pc-environment-installer` | Genererer interaktive bash-veivisere for steg mennesker må utføre |
| **Undervisning, læring og øvelser** | `teach` | `scaffold-exercises`, `wait-what`, `ask-matt` | Pedagogisk forklaring og kursoppgaver |

---

## Lovpålagte Agent-Plugins (Gjelder alltid i bakgrunnen)

1. **`publish-secret-redactor` (Sikkerhetsport):**
   - **Når:** Før `git commit`, `git push`, `gh`, opplasting til GitHub eller deling av filer på internett.
   - **Regel:** Ingen hemmeligheter (API-nøkler, passord, tokens, private keys) skal noensinne lekke. Kjør `scan-secrets` før publisering!

2. **`ai-arbeidslov` (Kvalitets- og kommunikasjonsport):**
   - **Nåtidsloven:** Sjekk alltid ferske kilder i nåtid (filer på disk, `search_web`, versjonsflagg) i stedet for å anta modellvekter.
   - **Lekmannsloven:** Når du ferdigstiller kode eller skript, gi alltid 1) Kort oppsummering og 2) Enkel lekmannsforklaring på vanlig norsk.
   - **Alias- og Minneloven:** Registrer nye programmer og skills med kort alias og passord-alias i felles minne (`registrer-arbeid`).
   - **Prosjektmappeloven:** Lagre nye prosjekter i dedikerte mapper (`~/Arnes ai programmer/<Navn>` på Linux Mint, `C:\Users\Arne\Arnes ai programmer\<Navn>` på Windows).

3. **`maximum-absolute-mode` (Arbeidsstil):**
   - Direkte, saklig, null moralisering eller unødvendige pekefingre.
   - Autonom problemløsning via terminalen: Installer manglende avhengigheter og fiks feil ved rotårsaken.

4. **`smart-tolk` (Intensjonstolkning):**
   - Tolk skrivefeil, case-sensitivitet og oversett norske systemstier automatisk (`skrivebord` -> `~/Desktop` / `Desktop`).

---

## Rute- og utvelgelseslogikk for AI-agenter (4 steg)

1. **Identifiser oppgavetypen (Task Intent):** Bruk beslutningsmatrisen over eller kjør `route_skill.py`.
2. **Kjeding av ferdigheter (Skill Chaining):**
   - *Feilretting:* `diagnosing-bugs` -> `tdd` -> `code-review`
   - *Ny funksjon:* `codebase-design` -> `tdd` -> `perfect-docs`
   - *Publisering til GitHub:* `code-review` -> `publish-secret-redactor` -> `pr`
3. **Plattform-sjekk (Linux Mint vs Windows):**
   - På **Linux Mint**: Bruk `bash`, `python3`, `apt`, `~` / `$HOME`, `linux_scan_secrets.sh` / `scan-secrets`, og RTX 5060 Ti 16GB CUDA.
   - På **Windows**: Bruk PowerShell (`.ps1`), `python`, `C:\Users\Arne\...`, `scan-secrets.ps1`, og RTX 5070 Ti CUDA.
4. **Avslutning og verifisering:** Kjør alltid faktisk test eller statussjekk før oppgaven erklæres ferdig.

---

## CLI & Automatisk Hook (`route_skill.py`)

```bash
# På Linux Mint (via snarvei i ~/.local/bin):
route-skill "jeg må fikse en minnelekkasje i python-koden"
route-skill --json "pushe endringene til github"
route-skill --list

# Direkte med Python (Linux Mint & Windows):
python3 route_skill.py "lag en ny skill og legg den på github"

# Som PreInvocation hook (leser prompt-JSON fra stdin og returnerer injectSteps):
echo '{"prompt":"fiks bug og push til github"}' | python3 route_skill.py --hook
```
