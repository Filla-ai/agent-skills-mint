---
name: lokal-tale-oversetter
description: >-
  Lokal tale-til-tekst og oversettelse på CPU eller CUDA GPU (RTX 5060 Ti på Linux Mint / RTX 5070 Ti på Windows)
  med faster-whisper. Bruk denne skillen når brukeren vil transkribere eller oversette lydfiler
  (.ogg, .wav, .mp3, .m4a) lokalt og raskt uten sky-API, eller benchmarke CPU mot GPU.
---

# Lokal Tale-Oversetter

Dette verktøyet transkriberer eller oversetter tale lokalt ved hjelp av `faster-whisper` på enten CPU (`int8`) eller NVIDIA CUDA GPU (`float16`).

## Kjøring på Linux Mint

Opprett et isolert miljø første gang (kun én gang):
```bash
uv venv "$HOME/.cache/lokal-tale-venv"
uv pip install --python "$HOME/.cache/lokal-tale-venv/bin/python" faster-whisper
```

Kjør transkripsjon eller oversettelse:
```bash
"$HOME/.cache/lokal-tale-venv/bin/python" \
  "$HOME/.agents/skills/lokal-tale-oversetter/scripts/tale_oversetter.py" \
  --input "<sti-til-lydfil>" \
  --model small \
  --device auto \
  --task transcribe
```

## Kjøring på Windows 11

```powershell
& "C:\Users\Arne\Arnes ai programmer\LokalTaleOversetter\.venv\Scripts\python.exe" `
  "C:\Users\Arne\Arnes ai programmer\LokalTaleOversetter\tale_oversetter.py" `
  --input "<sti-til-lydfil>" `
  --model small `
  --device auto `
  --task translate
```

## Valg
- `--device auto|cpu|cuda`: `auto` prøver GPU først og faller tilbake til CPU.
- `--task transcribe|translate`: `transcribe` beholder originalspråket; `translate` oversetter direkte til engelsk.
- `--model tiny|base|small|medium|large-v3-turbo`: Velg balanse mellom fart og nøyaktighet.
- `--benchmark`: Kjører både CPU og GPU på samme fil og viser tidsbruk og sanntidsfaktor (RTF).
- `--json`: Skriver strukturert JSON-output.
