---
name: photoreal-animation-video
description: >-
  Transform animated images (GIF, WebP, APNG, 2D/3D cartoons, CGI, illustrations) and videos
  into photorealistic images, 60 FPS cinematic animations, or live-action style video clips.
  Supports both Arne's Windows 11 (Antigravity + RTX 5070 Ti) and Linux Mint (Hermes + RTX 5060 Ti 16GB,
  32GB DDR5, Ryzen 5 9600X). Activate whenever the user wants to make an animated image, GIF,
  illustration, cartoon, or video look photorealistic, lifelike, or filmed with a real cinema camera.
---

# Photorealistic Animation & Video Studio (`photoreal-animation-video`)

Turns animated images (`.gif`, `.webp`, `.apng`, `.png`), 2D/3D illustrations, and videos (`.mp4`, `.mov`, `.mkv`, `.webm`) into photorealistic, cinema-grade imagery and 60 FPS video using `Fotorealisme-Studio`.

## Environment & Hardware Profiles (Auto-Select by OS / Runtime)

Select the profile matching the current host OS and agent runtime:

### Profile A: Windows 11 + Antigravity (Arne – RTX 5070 Ti 16 GB)
- **Photoreal Engine CLI:** `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py`
- **GPU AI Super-Resolution (Real-ESRGAN Vulkan):** `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\bin\realesrgan\realesrgan-ncnn-vulkan.exe`
- **GPU AI Frame Interpolation (RIFE v4.6 Vulkan):** `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\bin\rife\rife-ncnn-vulkan.exe`
- **FFmpeg 9.0:** `C:\Program Files\FFmpeg\bin\ffmpeg.exe`
- **Default Media Output Folders:**
  - Project images: `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\bilder\`
  - Project videos: `C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\videoer\`
- **Image Generation (Workflow 2):** Antigravity `image-generator` subagent + `read_file` for keyframe inspection.

### Profile B: Linux Mint + Hermes (RTX 5060 Ti 16 GB / 32 GB DDR5 / Ryzen 5 9600X)
- **Base Directory:** `${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}`
- **Photoreal Engine CLI:** `${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}/scripts/linux_photoreal_engine.py`
- **GPU AI Super-Resolution (Real-ESRGAN Vulkan):** auto-discovered via `$REALESRGAN_BIN`, `bin/realesrgan/realesrgan-ncnn-vulkan`, `~/.local/bin/`, or `$PATH` (`realesrgan-ncnn-vulkan`).
- **GPU AI Frame Interpolation (RIFE v4.6 Vulkan):** auto-discovered via `$RIFE_BIN`, `bin/rife/rife-ncnn-vulkan`, `~/.local/bin/`, or `$PATH` (`rife-ncnn-vulkan`).
- **FFmpeg / FFprobe:** auto-discovered via `$FFMPEG_BIN` / `$PATH` (`/usr/bin/ffmpeg`).
- **Default Media Output Folders:**
  - Project images: `${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}/bilder/`
  - Project videos: `${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}/videoer/`
- **Hardware Tuning (Built into `linux_photoreal_engine.py`):**
  - **RTX 5060 Ti 16 GB VRAM:** Vulkan `-g 0` (override with `--gpu-id` / `VULKAN_GPU_ID`), `-t 0` auto-tiling (`--tile-size 512` for heavy 4K upscales), `-j 2:2:2`, optional `--encoder nvenc` (falls back to `libx264` automatically if NVENC is absent).
  - **Ryzen 5 9600X (6C/12T):** Parallel `ThreadPoolExecutor` frame grading & resizing (`--workers`, default up to 8 threads, OpenCV internal threads capped at 2).
  - **32 GB DDR5 RAM:** Rolling 3-frame window for 180° shutter motion blur (constant low RAM footprint even on long 60 FPS clips).
- **Image Generation (Workflow 2 in Hermes):** Use Hermes' configured vision/file-read tool to inspect extracted keyframes and Hermes' active image-generation tool/API (or local diffusion workflow) to re-render keyframes with the camera prompt anchors below.

---

## Workflow 1: Direct Video / Animated GIF-to-Photoreal Enhancement (`enhance`)

Use this workflow when the user provides an existing animated GIF, WebP, or video and wants to preserve the exact motion/composition while making the textures, lighting, frame rate, and optics look photorealistic.

**Windows (PowerShell – Profile A):**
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

**Linux Mint / Hermes (Bash – Profile B):**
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
*(Pass `--encoder nvenc` on Profile B for faster RTX 5060 Ti hardware encoding when FFmpeg has `h264_nvenc`.)*

### What `enhance` Does Under the Hood:
1. **De-Cartoon & Cel-Shading Gradient Reconstruction:** Breaks flat cartoon color bands and harsh black outlines into continuous natural light roll-off via edge-aware bilateral decomposition.
2. **Photorealistic Neural Texture Synthesis (`realesrgan-x4plus`):** Runs the photographic (non-anime) Real-ESRGAN model on GPU (RTX 5070 Ti / RTX 5060 Ti) so the neural network hallucinates real-world surface micro-detail instead of flat vector lines.
3. **LAB Micro-Contrast & Multi-Scale Lens Clarity:** Restores 3D depth perception using CLAHE in LAB color space and dual-band unsharp masking.
4. **Cinema Optics & ACES/Film Grading:** Applies physical specular highlight bloom, radial lens vignette, saturation roll-off on artificial neon primaries, and 35mm organic sensor grain (`kodak-vision3`, `arri-alexa`, `natural-cinema`, `cyberpunk-neon`, or `nordic-crisp`).
5. **60 FPS AI Frame Interpolation & 180° Shutter Blur:** Uses RIFE (`rife-ncnn-vulkan`) on GPU to convert choppy 10–24 FPS animations into fluid 60 FPS video with realistic cinema shutter motion blur.

---

## Workflow 2: Full Generative AI Re-Imagining of Cartoon/Animated Scenes (`extract-keyframes` -> Image Generation -> `morph-keyframes`)

When the source is a stylized 2D cartoon, pixel art, or sketch animation that requires **complete structural transformation into a real photograph** (real human skin, real fur, real water/metal, real photography lighting):

1. **Extract Keyframes** from the user's animated GIF or video:

   **Windows (PowerShell – Profile A):**
   ```powershell
   python "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py" extract-keyframes `
     --input "C:\path\to\cartoon.gif" `
     --output-dir "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\bilder\keyframes" `
     --count 3
   ```

   **Linux Mint / Hermes (Bash – Profile B):**
   ```bash
   FOTOREAL="${FOTOREALISME_HOME:-$HOME/Fotorealisme-Studio}"
   python3 "$FOTOREAL/scripts/linux_photoreal_engine.py" extract-keyframes \
     --input "/path/to/cartoon.gif" \
     --output-dir "$FOTOREAL/bilder/keyframes" \
     --count 3
   ```

2. **Inspect the extracted keyframes** using the active agent's image/file inspection tool (`read_file` in Antigravity, or Hermes' vision/file tool) to understand the exact subject, pose, camera angle, colors, and action across the frames.
3. **Re-render keyframes as ultra-photorealistic RAW photographs** (via Antigravity's `image-generator` subagent on Profile A, or Hermes' configured image-generation tool/API on Profile B):
   - Always include camera & optical anchors in the prompt:
     `"RAW photograph, shot on ARRI Alexa 65 with Zeiss Master Prime 50mm f/1.4 lens, natural subsurface scattering, realistic micro-skin/surface texture, volumetric physical lighting, shallow depth of field, Kodak Vision3 500T film stock, 8k photorealistic"`
   - Pass the previous generated keyframe as a reference image so lighting, identity, and camera angle remain locked across keyframes.
4. **Synthesize a 60 FPS Photorealistic Video** from the generated keyframes via dense optical flow (`morph-keyframes`) or 3D parallax (`animate-photo`):

   **Windows (PowerShell – Profile A):**
   ```powershell
   python "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py" morph-keyframes `
     --keyframes "C:\path\to\real_kf1.png" "C:\path\to\real_kf2.png" `
     --output "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\videoer\reimagined_photoreal.mp4" `
     --duration 5.0 `
     --fps 60 `
     --preset kodak-vision3
   ```

   **Linux Mint / Hermes (Bash – Profile B):**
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

---

## Workflow 3: Bring a Single Photorealistic Image to Life (`animate-photo`)

When transforming a single image (or a single re-rendered cartoon frame) into a living, breathing 60 FPS video clip (great for desktop wallpapers, video intros, or `360x360` LCD themes):

**Windows (PowerShell – Profile A):**
```powershell
python "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\scripts\photoreal_engine.py" animate-photo `
  --input "C:\path\to\photoreal_image.png" `
  --output "C:\Users\Arne\Arnes ai programmer\Fotorealisme-Studio\videoer\living_photo.mp4" `
  --duration 6.0 `
  --fps 60 `
  --preset arri-alexa
```
- Add `--resolution 360x360` if the output is intended for Arne's ID-COOLING FX360 round LCD cooler screen (`id-cooling-fx-template` skill).

**Linux Mint / Hermes (Bash – Profile B):**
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
