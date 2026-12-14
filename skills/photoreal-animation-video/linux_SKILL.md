---
name: linux-photoreal-animation-video
platform: linux-mint-hermes
hardware: NVIDIA RTX 5060 Ti 16GB / 32GB DDR5 / AMD Ryzen 5 9600X
description: >-
  [VERSJON: LINUX MINT / HERMES] Transform animated images (GIF, WebP, APNG, 2D/3D cartoons,
  CGI, illustrations) and videos into photorealistic images, 60 FPS cinematic animations, or
  live-action style video clips on Linux Mint with Hermes (NVIDIA RTX 5060 Ti 16GB, 32GB DDR5,
  AMD Ryzen 5 9600X).
---

> **MERKING / VERSJON:** `LINUX MINT + HERMES`  
> **Maskinvare:** NVIDIA RTX 5060 Ti 16 GB · 32 GB DDR5 · AMD Ryzen 5 9600X (6C/12T)  
> **Motor:** `${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}/scripts/linux_photoreal_engine.py`

# Photorealistic Animation & Video Studio – Linux Mint / Hermes Edition

Standalone Linux Mint + Hermes skill file paired with `linux_photoreal_engine.py`.
Optimized for **NVIDIA RTX 5060 Ti (16 GB VRAM)**, **32 GB DDR5 RAM**, and **AMD Ryzen 5 9600X (6C/12T)**.

## Paths & Auto-Discovery (Portable Linux)

- **Base Folder:** `${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}`
- **Engine CLI:** `${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}/scripts/linux_photoreal_engine.py`
- **Binaries (auto-discovered from `bin/`, `~/.local/bin`, `/usr/local/bin`, `/usr/bin`, or env vars):**
  - `realesrgan-ncnn-vulkan` (`$REALESRGAN_BIN`)
  - `rife-ncnn-vulkan` (`$RIFE_BIN`, model dir `$RIFE_MODEL_DIR`)
  - `ffmpeg` / `ffprobe` (`$FFMPEG_BIN` / `$FFPROBE_BIN`)
- **Output Folders:** `$FOTOREALISME_HOME/bilder/` and `$FOTOREALISME_HOME/videoer/`

---

## Workflow 1: Direct Video / GIF-to-Photoreal (`enhance`)

```bash
FOTOREAL="${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}"
python3 "$FOTOREAL/scripts/linux_photoreal_engine.py" enhance \
  --input "/path/to/input_animation.gif" \
  --output "$FOTOREAL/videoer/fotorealistisk_utdata.mp4" \
  --scale 2 \
  --target-fps 60 \
  --preset kodak-vision3 \
  --decartoon 0.65 \
  --grain 0.018 \
  --bloom 0.22 \
  --motion-blur 0.22 \
  --workers 8 \
  --encoder libx264
```
- Use `--encoder nvenc` for faster RTX 5060 Ti hardware encoding (auto-falls back to `libx264` if `h264_nvenc` is unavailable).
- Use `--tile-size 512` if upscaling very large 4K frames.

## Workflow 2: Generative Re-Imagining (`extract-keyframes` -> Hermes Image Gen -> `morph-keyframes`)

1. Extract keyframes:
   ```bash
   FOTOREAL="${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}"
   python3 "$FOTOREAL/scripts/linux_photoreal_engine.py" extract-keyframes \
     --input "/path/to/cartoon.gif" \
     --output-dir "$FOTOREAL/bilder/keyframes" \
     --count 3
   ```
2. Inspect keyframes with Hermes' vision/file tool.
3. Re-render keyframes as RAW photographs using Hermes' active image-generation tool with camera anchors:
   `"RAW photograph, shot on ARRI Alexa 65 with Zeiss Master Prime 50mm f/1.4 lens, natural subsurface scattering, realistic micro-skin/surface texture, volumetric physical lighting, shallow depth of field, Kodak Vision3 500T film stock, 8k photorealistic"`
   Pass the previous generated keyframe as reference to keep identity and lighting locked.
4. Synthesize 60 FPS video:
   ```bash
   FOTOREAL="${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}"
   python3 "$FOTOREAL/scripts/linux_photoreal_engine.py" morph-keyframes \
     --keyframes "$FOTOREAL/bilder/real_kf1.png" "$FOTOREAL/bilder/real_kf2.png" \
     --output "$FOTOREAL/videoer/reimagined_photoreal.mp4" \
     --duration 5.0 \
     --fps 60 \
     --preset kodak-vision3 \
     --workers 8
   ```

## Workflow 3: Animate Single Photorealistic Image (`animate-photo`)

```bash
FOTOREAL="${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}"
python3 "$FOTOREAL/scripts/linux_photoreal_engine.py" animate-photo \
  --input "/path/to/photoreal_image.png" \
  --output "$FOTOREAL/videoer/living_photo.mp4" \
  --duration 6.0 \
  --fps 60 \
  --preset arri-alexa \
  --workers 8
```
