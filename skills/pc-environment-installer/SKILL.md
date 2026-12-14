---
name: pc-environment-installer
description: >-
  Installasjon, oppsett, isolering og feilsøking av programvare, pakkebehandlere,
  CLI-verktøy og utviklermiljøer (apt, Python/uv, Node.js/npm, Git, PyTorch/CUDA for RTX 5060 Ti/5070 Ti, winget)
  på Arnes Linux Mint og Windows 11 PC-er. Brukes når brukeren ber om å installere, oppdatere,
  sette opp eller reparere verktøy, avhengigheter eller kjøremiljøer.
---

# PC Environment Installer – Linux Mint & Windows 11

Denne skillen sikrer at programvare, runtime-miljøer, pakker og verktøy installeres rent, isolert og verifisert på både **Linux Mint** og **Windows 11**.

---

## Profil A: Linux Mint (Hermes / Claude Code / Bash / RTX 5060 Ti 16GB)

### 1. Systempakker & CLI-verktøy
- Oppdater og installer systempakker med `apt`:
  ```bash
  sudo apt-get update && sudo apt-get install -y git curl jq ripgrep python3-venv python3-pip ffmpeg
  ```
- Installer `gh` (GitHub CLI) ved behov via offisiell apt-repo eller `curl`.
- Installer `uv` (lynrask Python-pakkebehandler) i brukerscope:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

### 2. Python & CUDA-akselerasjon (RTX 5060 Ti 16GB)
- **Alltid isolerte miljøer:** Forurens aldri system-Python (`/usr/bin/python3` / PEP 668 `externally-managed-environment`). Bruk `uv venv` eller `python3 -m venv .venv`:
  ```bash
  mkdir -p "$HOME/Arnes ai programmer/<ProsjektNavn>"
  cd "$HOME/Arnes ai programmer/<ProsjektNavn>"
  uv venv .venv
  source .venv/bin/activate
  ```
- **PyTorch med CUDA (Blackwell / RTX 50-serien):**
  ```bash
  uv pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
  ```
  Verifiser GPU: `python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"`

### 3. PATH-hygiene på Linux Mint
- Sjekk at `$HOME/.local/bin` er i `PATH` (legg til i `~/.bashrc` hvis det mangler):
  ```bash
  grep -q '.local/bin' ~/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
  export PATH="$HOME/.local/bin:$PATH"
  ```

---

## Profil B: Windows 11 (Antigravity / PowerShell / RTX 5070 Ti)

### 1. UAC & Rettighetshåndtering (Brukerscope først)
- **Winget User-scope:**
  ```powershell
  winget install --id <Package.Id> --scope user --accept-package-agreements --accept-source-agreements --silent
  ```
- **Portable / Min-varianter:** Foretrekk `Git.MinGit` / brukerscope ved UAC-sperrer.

### 2. Python & GPU-akselerasjon (RTX 5070 Ti)
```powershell
cd "C:\Users\Arne\Arnes ai programmer\<ProsjektNavn>"
uv venv .venv
.venv\Scripts\activate
uv pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
```

### 3. PATH-oppdatering i pågående PowerShell-økt
```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
```

---

## Verifisering (Begge plattformer)
Rapporter aldri at en installasjon er fullført før du har kjørt en faktisk verifikasjonstest (`<verktøy> --version` eller import-/oppstartstest).
