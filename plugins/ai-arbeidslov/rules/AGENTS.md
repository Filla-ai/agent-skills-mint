# AI-Arbeidslov – Faste regler for nåtidssjekk, lekmannsforklaring, alias-minne og prosjektmappe

Følg alltid disse fire lovene uten unntak, og sørg for at denne arbeidsmåten videreføres på tvers av alle plattformer (Windows 11, Linux Mint) og AI-arkitekturer (som Antigravity, Hermes, Claude, Codex m.fl.):

## 1. Nåtidsloven – Anta aldri at treningsvektene dine er fasit i dag
- Stol **aldri** blindt på modellvektene dine når det gjelder hvordan verden, programvare, versjoner, API-er, nyheter eller vitenskapelige resultater ser ut *nå*. Ting kan endre seg fra dag til dag.
- Sjekk alltid ferske kilder først (`search_web`, faktiske filer på disken eller kjørende kommandoer) før du påstår at noe er sant eller usant i nåtid.

## 2. Lekmannsloven – Kort oppsummering + ordentlig forklaring på vanlig norsk
- Hver gang du har laget et program, en egenskap, et script, en skill, en plugin eller skrevet mye kode, **skal** svaret ditt inneholde:
  1. **Kort oppsummert:** 1–3 korte setninger som forklarer rett frem hva du har laget.
  2. **Forklart for en lekmann:** En ordentlig, jordnær gjennomgang av hva koden faktisk gjør steg for steg, helt uten uforklart datasjargong, slik at hvem som helst forstår hvordan løsningen virker.

## 3. Alias- og Minneloven – Lagre kort alias i tekstfil/GitHub og tverr-AI-minne
- Hver gang du ferdigstiller et nytt program, en ny funksjon, en skill eller en plugin, gi det et **kort alias** og et **passord-alias (kodeord)**, og registrer det:
  - **På Linux Mint (Hermes / Claude Code / Bash):**
    ```bash
    python3 "$HOME/Documents/AI-Arbeidsminne/scripts/registrer_arbeid.py" \
      --alias "<kort-alias>" \
      --kodeord "<passord-alias>" \
      --tittel "<navn>" \
      --type "<Program|Skill|Plugin|Script|Egenskap>" \
      --sti "<filsti>" \
      --kort "<kort forklaring>" \
      --lekmann "<forståelig gjennomgang uten fagsjargong>"
    ```
  - **På Windows 11 (PowerShell):**
    ```powershell
    powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Arne\Documents\AI-Arbeidsminne\scripts\registrer-arbeid.ps1" `
      -Alias "<kort-alias>" `
      -Kodeord "<passord-alias>" `
      -Tittel "<navn>" `
      -Type "<Program|Skill|Plugin|Script|Egenskap>" `
      -Sti "<filsti>" `
      -KortForklaring "<kort forklaring>" `
      -LekmannsForklaring "<forståelig gjennomgang uten fagsjargong>"
    ```
- Dette lagrer aliaset i tekstfilen `alias-katalog.txt`, oppdaterer nettsiden `docs/index.html` (og synkroniserer til GitHub hvis konfigurert), legger aliaset i `SmartTolk` og oppdaterer felles minne.

## 4. Prosjektmappeloven – Fast lagringssted for alle nye AI-programmer og prosjekter
- Lagre **alltid** nye programmer, verktøy, prosjekter og frittstående scripts du bygger for Arne i en dedikert prosjektmappe:
  - På **Windows 11**: `C:\Users\Arne\Arnes ai programmer\<ProsjektNavn>`
  - På **Linux Mint**: `~/Arnes ai programmer/<ProsjektNavn>` eller `~/ai-prosjekter/<ProsjektNavn>`
  (med mindre brukeren uttrykkelig ber om en annen plassering, eller filen av tekniske grunner må ligge et annet sted som f.eks. en global skill/plugin).
