---
name: smart-tolk
description: >-
  Administrer SmartTolk-ordlisten (aliases.json), vis læringsloggen over automatiske rettelser,
  eller installer SmartTolk i Hermes (~/.hermes) på Linux Mint og Windows.
---

# SmartTolk – Administrasjon og Oversikt

SmartTolk holder oversikt over skrivefeil, case-forskjeller, norske mappenavn og lagrede selvfølgeligheter på både Linux Mint og Windows 11.

## Viktige filer
- **Linux Mint CLI / Hook**: `~/.gemini/config/plugins/smart-tolk/scripts/smart_tolk.py` (snarvei: `smart-tolk`)
- **Personlig ordbok**: `~/Documents/SmartTolk/aliases.json` (Windows: `C:\Users\Arne\Documents\SmartTolk\aliases.json`)
- **Lesbar læringslogg**: `~/Documents/SmartTolk/rettelser.md`

## Nyttige kommandoer (Linux Mint)
- Vis lagrede aliaser og siste rettelser:
  `smart-tolk list`
- Lagre ny kontakt, mappe, kommando eller snarvei:
  `smart-tolk learn <contacts|folders|commands|custom> "<kortnavn>" "<verdi>"`
- Logg manuell rettelse:
  `smart-tolk log "<skrevet>" "<riktig>" "<kategori>"`

## Nyttige kommandoer (Windows)
- `C:\Users\Arne\Documents\SmartTolk\bin\smart-tolk.exe list`
- `C:\Users\Arne\Documents\SmartTolk\bin\smart-tolk.exe learn <contacts|folders|commands|custom> "<kortnavn>" "<verdi>"`
