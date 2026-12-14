---
name: code-reengineer-or-safe
description: >-
  Statisk kodevurdering som avgjør om en kodesnutt, fil eller et repo er
  «trygg å beholde/bruke» eller «bør reengineres» (skrives om, refaktoreres
  eller sikres). Scorer både Sikkerhet/tillit og Vedlikeholdbarhet/kvalitet.
  Aktiver ved forespørsler som: bør koden reengineres, er koden trygg,
  trygg å bruke, kodevurdering, code review, refactor or rewrite, safe to use,
  is this code safe, should we rewrite or keep this code.
---

# Code Reengineer or Safe – Statisk Beslutningsrammeverk

Denne skillen vurderer kildekode (snutt, enkeltfil eller repo) langs to uavhengige akser og gir en tydelig hovedkonklusjon:
- **«Trygg å beholde/bruke»** *(eventuelt med mindre, konkrete utbedringer)*
- **«Bør reengineres»** *(skrives om, refaktoreres strukturelt eller sikres før bruk)*
- **«Kan ikke vurderes statisk – anbefal isolert analyse av spesialist»** *(ved binærfiler eller tungt obfuskert kode)*

---

## 1. Absolutte Sikkerhetsregler under Vurderingen (Kun Statisk Analyse)

1. **ALDRI kjør, importer, bygg eller evaluer** ukjent eller mistenkelig kode under analysen.
2. **ALDRI installer avhengigheter** (`npm install`, `pip install`, `cargo build` osv.), da `postinstall`-skript, `setup.py` og byggehooker kan eksekvere skadevare.
3. **Kun leseverktøy er tillatt:** Filvisning (`read_file`), tekstsøk (`grep`) og inspeksjon av manifestfiler (`package.json`, `requirements.txt`, `pyproject.toml`, `Cargo.toml`, `.github/workflows/*`).
4. **Unntak for egne tester:** Kjøring av eksisterende tester eller lintere er *kun* tillatt dersom brukeren eksplisitt har bekreftet at koden er egen og pålitelig.
5. **Avgrensning mot binærer/obfuskering:** Reverse-engineering av kompilert binærkode eller malware er utenfor omfanget. Hvis koden er en binærfil, pakket med obfuskator (`eval(atob(...))`, base64-lastere, komprimerte byte-tabeller) eller bevisst skjult, skal du **ikke gjette**, men konkludere:
   > **Konklusjon:** *Kan ikke vurderes statisk – anbefal isolert analyse av spesialist (sandkasse/reverse-engineering).*

---

## 2. Stegvis Arbeidsflyt

### Steg 1: Avgrens omfang og kontekst
Fastslå kort:
- **Språk, rammeverk og formål:** Hva påstår koden at den gjør?
- **Opphav og bruksområde:** Er det egen kode, tredjepartsbibliotek eller ukjent skript? Skal den kjøre i produksjon, med admin-rettigheter eller lokalt?
- **Overflatesjekk:** Er hele kildekoden lesbar i klartekst, eller finnes det skjulte/obfuskerte deler?

### Steg 2: Vurder Akse 1 – Sikkerhet & Tillit (Score 1–5)
Undersøk koden statisk for:
- **Skadelig oppførsel / bakdører:** Uventede nettverkskall (eksfiltrering av miljøvariabler, SSH-nøkler, tokens), skjulte prosesskall, endring av oppstartsfiler/autorun.
- **Farlig eksekvering & injeksjon:** Usikret `eval`, `exec`, `Invoke-Expression`, `os.system` / `subprocess` med `shell=True` og ukontrollert input, SQL-injeksjon, usikker deserialisering (`pickle.loads`, `yaml.load`), path traversal.
- **Hemmeligheter & tilgang:** Hardkodede API-nøkler, passord, private nøkler eller manglende autentisering/autorisasjon.
- **Avhengigheter & Supply Chain:** Typosquatting i pakkenavn, upinnede versjoner fra utrygge kilder, mistenkelige installasjonshooker (`preinstall`/`postinstall`).

| Score | Nivå | Kriterium |
| :--- | :--- | :--- |
| **5/5** | Svært trygg | Ingen farlige mønstre, ryddig input-validering, trygge avhengigheter. |
| **4/5** | Trygg | Kun ubetydelige merknader (f.eks. mangler streng typing på ufarlig input). |
| **3/5** | Betinget trygg | Mindre svakheter som enkelt kan fikses lokalt (f.eks. mangler timeout på nettverkskall). |
| **2/5** | Utrygg | Alvorlige sårbarheter (injeksjon, hardkodede nøkler, farlig `shell=True`). Krever sikring/omskriving. |
| **1/5** | Kritisk / Mistenkelig | Tegn til skadevare, bakdør, obfuskert nyttelast eller kritisk RCE. Skal ikke kjøres. |

### Steg 3: Vurder Akse 2 – Vedlikeholdbarhet & Kvalitet (Score 1–5)
Undersøk om koden er teknisk sunn å bygge videre på:
- **Arkitektur & struktur:** Ansvarsdeling (god modularitet vs. «gudefunksjon»/spagettikode på 1000+ linjer), duplisering, global muterbar tilstand.
- **Feilhåndtering & robusthet:** Slukes feil stille (`except: pass` / tomme `catch`-blokker)? Håndteres edge-cases og ressurslukking?
- **Lesbarhet & standarder:** Meningsfulle navn, konsistent struktur, fravær av magiske tall og død kode.
- **Testbarhet & moderne praksis:** Er logikken koblet så tett til I/O eller globale variabler at den ikke kan testes? Brukes utdaterte eller utgåtte API-er?

| Score | Nivå | Kriterium |
| :--- | :--- | :--- |
| **5/5** | Høy kvalitet | Modulær, lettlest, robust feilhåndtering og enkel å teste. |
| **4/5** | God kvalitet | Fungerer godt, kun små kosmetiske forbedringspunkter. |
| **3/5** | Akseptabel (Teknisk gjeld) | Noe rotete eller mangelfull feilhåndtering, men billigere å flikke på enn å skrive om. |
| **2/5** | Lav kvalitet | Spagettikode, tause feil, høy kompleksitet. Bør refaktoreres/reengineres. |
| **1/5** | Uholdbar | Fundamentalt ødelagt logikk, umulig å vedlikeholde sikkert. Full omskriving anbefales. |

---

## 3. Beslutningsmatrise

Bruk poengene fra Akse 1 og Akse 2 til å velge hovedkonklusjon:

1. **«Kan ikke vurderes statisk – anbefal isolert analyse av spesialist»**
   - Brukes *alltid* hvis koden er binær, kompilert eller tungt obfuskert.
2. **«Bør reengineres»** *(Presiser om det gjelder **Sikkerhet**, **Arkitektur/Kvalitet**, eller **Begge**)*
   - Brukes hvis **Sikkerhet & Tillit ≤ 2**, ELLER **Vedlikeholdbarhet & Kvalitet ≤ 2**, ELLER begge akser ligger på **3** med strukturelle svakheter som gjør videreutvikling risikabel.
   - Skill tydelig mellom:
     - *Reengineering for sikkerhet* (fjerne sårbarheter, isolere kall, bytte ut farlige funksjoner).
     - *Arkitekturell refaktorering* (splitte opp moduler, rydde opp i tilstand og feilhåndtering).
     - *Total omskriving (Rewrite)* (når grunnmuren er så svak at reparasjon koster mer enn nybygg).
3. **«Trygg å beholde/bruke»**
   - Brukes når **Sikkerhet & Tillit ≥ 4** og **Vedlikeholdbarhet & Kvalitet ≥ 3** (eller Sikkerhet = 3 der en triviell 2-linjers fiks oppgis direkte i svaret).

---

## 4. Fast Rapportmal for Svar til Bruker

Lever alltid vurderingen i dette strukturerte og kortfattede formatet:

```markdown
## Dom: [Trygg å beholde/bruke | Bør reengineres | Kan ikke vurderes statisk]

- **Sikkerhet & Tillit:** [X/5] – [Kort begrunnelse på én linje]
- **Vedlikeholdbarhet & Kvalitet:** [Y/5] – [Kort begrunnelse på én linje]
- **Kontekst & Omfang:** [Språk, antatt formål og hva som ble gransket statisk]

### Viktigste funn
- **[Kritisk/Høy/Middels/Lav] (Sikkerhet | Kvalitet):** `fil:linje` – Beskrivelse av funnet og hvorfor det betyr noe.

### Anbefalt tiltak
- [Konkret handlingsplan: Enten «Kan tas i bruk som den er», «Fiks disse X punktene før bruk», «Refaktorer modul Y», eller «Skriv om fra bunnen med følgende struktur...»]
```
