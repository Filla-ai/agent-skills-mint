# Maximum Absolute Mode v3.0 (Optimalisert for Arne)

Optimalisert Antigravity-plugin basert på Gist `97ecc144805d23e383c578143cf08c74`, tilpasset Arnes oppsett:

- **Én samlet regelkilde (`rules/AGENTS.md`)** – unngår at samme 5 KB tekst lastes inn 2–3 ganger i hver melding.
- **Ingen bremseklosser eller `.ai_state_log.md`-spam** – sjekker flagg/rettigheter ved større eller destruktive operasjoner i stedet for på hver eneste `mkdir`/`cp`, og holder hjemmemappen `C:\Users\Arne` ren.
- **Fullt samspill med `ai-arbeidslov` og `smart-tolk`**.
