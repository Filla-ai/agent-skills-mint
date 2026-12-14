# SmartTolk

Automatisk tolk for skrivefeil, feil syntaks, case-sensitivitet, norske mappenavn (`skrivebord` → `C:\Users\Arne\Desktop`), kontakter og kommandoer.

## Slik fungerer det
1. **Lynrask lokal hook (`smart-tolk.exe`)**: Kjører på få millisekunder før hver melding uten bakgrunnsprosesser eller minnebruk.
2. **Alltid-på tolkingsregler (`rules/AGENTS.md`)**: Sørger for at også mer komplekse skrivefeil, kommandoer og selvfølgelige e-poster/uttrykk blir forstått og husket videre.
3. **Full oversikt & læring**:
   - Vises som en kort `💡 SmartTolk`-notis direkte i samtalen når noe rettes.
   - Logges fortløpende til `C:\Users\Arne\Documents\SmartTolk\rettelser.md` og det visuelle panelet `C:\Users\Arne\Documents\SmartTolk\oversikt.html`.
