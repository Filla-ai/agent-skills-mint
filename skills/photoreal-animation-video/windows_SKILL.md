---
name: windows-photoreal-animation-video
platform: windows-11-antigravity
hardware: NVIDIA RTX 5070 Ti 16GB
description: >-
  [VERSJON: WINDOWS 11 / ANTIGRAVITY – ARNE] Transform animated images (GIF, WebP, APNG,
  2D/3D cartoons, CGI, illustrations) and videos into photorealistic images and 60 FPS
  cinematic video on Arne's Windows 11 PC with RTX 5070 Ti.
---

> **MERKING / VERSJON:** `WINDOWS 11 + ANTIGRAVITY (ARNE)`  
> **Maskinvare:** NVIDIA RTX 5070 Ti 16 GB  
> **Motor:** `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py`

# Photorealistic Animation & Video Studio – Windows 11 / Antigravity Edition

Turns animated images (`.gif`, `.webp`, `.apng`, `.png`), 2D/3D illustrations, and videos (`.mp4`, `.mov`, `.mkv`, `.webm`) into photorealistic, cinema-grade imagery and 60 FPS video using Arne's **RTX 5070 Ti GPU** pipeline (`Fotorealisme-Studio`) combined with the `image-generator` subagent.

## Key Paths on Arne's Windows PC

- **Photoreal Engine CLI:** `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py`
- **GPU AI Super-Resolution (Real-ESRGAN Vulkan):** `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\bin\realesrgan\realesrgan-ncnn-vulkan.exe`
- **GPU AI Frame Interpolation (RIFE v4.6 Vulkan):** `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\bin\rife\rife-ncnn-vulkan.exe`
- **FFmpeg 9.0:** `C:\Program Files\FFmpeg\bin\ffmpeg.exe`
- **Default Media Output Folders:**
  - Project images: `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\bilder\`
  - Project videos: `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\videoer\`

---

## Workflow 1: Direct Video / Animated GIF-to-Photoreal Enhancement (`enhance`)

```powershell
python "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py" enhance `
  --input "C:\path\to\input_animation.gif" `
  --output "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\videoer\fotorealistisk_utdata.mp4" `
  --scale 2 `
  --target-fps 60 `
  --preset kodak-vision3 `
  --decartoon 0.65 `
  --grain 0.018 `
  --bloom 0.22 `
  --motion-blur 0.22
```

## Workflow 2: Full Generative AI Re-Imagining (`extract-keyframes` -> `image-generator` -> `morph-keyframes`)

1. Extract keyframes:
   ```powershell
   python "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py" extract-keyframes `
     --input "C:\path\to\cartoon.gif" `
     --output-dir "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\bilder\keyframes" `
     --count 3
   ```
2. Inspect keyframes with `read_file`.
3. Invoke the `image-generator` subagent with camera & optical anchors:
   `"RAW photograph, shot on ARRI Alexa 65 with Zeiss Master Prime 50mm f/1.4 lens, natural subsurface scattering, realistic micro-skin/surface texture, volumetric physical lighting, shallow depth of field, Kodak Vision3 500T film stock, 8k photorealistic"`
   Pass the previous generated keyframe as a reference image to keep lighting and identity locked.
4. Synthesize 60 FPS video:
   ```powershell
   python "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py" morph-keyframes `
     --keyframes "C:\path\to\real_kf1.png" "C:\path\to\real_kf2.png" `
     --output "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\videoer\reimagined_photoreal.mp4" `
     --duration 5.0 `
     --fps 60 `
     --preset kodak-vision3
   ```

## Workflow 3: Bring a Single Photorealistic Image to Life (`animate-photo`)

```powershell
python "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py" animate-photo `
  --input "C:\path\to\photoreal_image.png" `
  --output "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\videoer\living_photo.mp4" `
  --duration 6.0 `
  --fps 60 `
  --preset arri-alexa
```
- Add `--resolution 360x360` for Arne's ID-COOLING FX360 round LCD cooler screen (`id-cooling-fx-template` skill).
