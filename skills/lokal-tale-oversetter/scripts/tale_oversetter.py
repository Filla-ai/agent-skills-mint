"""Lokal tale-til-tekst og oversettelse med faster-whisper (CPU og CUDA GPU)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any


def _register_cuda_dlls() -> None:
    """Legg til nvidia/*/bin fra venv i DLL-søkestien på Windows."""
    if os.name != "nt":
        return
    site_packages = Path(sys.prefix) / "Lib" / "site-packages" / "nvidia"
    if not site_packages.is_dir():
        return
    extra_paths = []
    for bin_dir in site_packages.glob("*/bin"):
        if bin_dir.is_dir():
            os.add_dll_directory(str(bin_dir))
            extra_paths.append(str(bin_dir))
    if extra_paths:
        os.environ["PATH"] = os.pathsep.join(extra_paths) + os.pathsep + os.environ.get("PATH", "")


_register_cuda_dlls()

from faster_whisper import WhisperModel


def run_once(
    audio_path: Path,
    model_size: str,
    device: str,
    task: str,
    language: str | None,
) -> dict[str, Any]:
    """Kjør én transkripsjon eller oversettelse og mål tidsbruk."""
    compute_type = "int8" if device == "cpu" else "float16"

    t0 = time.perf_counter()
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    load_time = time.perf_counter() - t0

    t1 = time.perf_counter()
    segments, info = model.transcribe(
        str(audio_path),
        task=task,
        language=language,
        beam_size=5,
        vad_filter=True,
    )
    text_parts = [seg.text.strip() for seg in segments if seg.text.strip()]
    infer_time = time.perf_counter() - t1

    duration = float(getattr(info, "duration", 0.0) or 0.0)
    rtf = (infer_time / duration) if duration > 0 else 0.0

    return {
        "device": device,
        "compute_type": compute_type,
        "model": model_size,
        "task": task,
        "detected_language": getattr(info, "language", None),
        "audio_duration_s": round(duration, 2),
        "model_load_s": round(load_time, 2),
        "inference_s": round(infer_time, 2),
        "total_s": round(load_time + infer_time, 2),
        "realtime_factor": round(rtf, 3),
        "text": " ".join(text_parts),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lokal tale-til-tekst og oversettelse (CPU / GPU)"
    )
    parser.add_argument("--input", required=True, help="Sti til lydfil (.ogg, .wav, .mp3, .m4a)")
    parser.add_argument("--model", default="small", help="Whisper-modell (tiny, base, small, medium, large-v3-turbo)")
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"], help="Kjør på cpu, cuda eller auto")
    parser.add_argument("--task", default="transcribe", choices=["transcribe", "translate"], help="transcribe eller translate (til engelsk)")
    parser.add_argument("--language", default=None, help="Språkkode (f.eks. no, en) eller la stå tom for auto")
    parser.add_argument("--benchmark", action="store_true", help="Kjør både CPU og GPU og sammenlign hastighet")
    parser.add_argument("--json", action="store_true", help="Skriv ut som JSON")
    args = parser.parse_args()

    audio_path = Path(args.input).expanduser().resolve()
    if not audio_path.is_file():
        print(f"Finner ikke lydfil: {audio_path}", file=sys.stderr)
        return 1

    if args.benchmark:
        results = []
        for dev in ("cpu", "cuda"):
            try:
                results.append(run_once(audio_path, args.model, dev, args.task, args.language))
            except Exception as exc:
                results.append({"device": dev, "error": str(exc)})
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            for r in results:
                if "error" in r:
                    print(f"[{r['device'].upper()}] FEIL: {r['error']}")
                else:
                    print(
                        f"[{r['device'].upper()}] lyd={r['audio_duration_s']}s | "
                        f"last={r['model_load_s']}s | infer={r['inference_s']}s | "
                        f"RTF={r['realtime_factor']}x\n  Tekst: {r['text']}"
                    )
        return 0

    device = args.device
    if device == "auto":
        try:
            res = run_once(audio_path, args.model, "cuda", args.task, args.language)
        except Exception:
            res = run_once(audio_path, args.model, "cpu", args.task, args.language)
    else:
        res = run_once(audio_path, args.model, device, args.task, args.language)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(
            f"[{res['device'].upper()}] lyd={res['audio_duration_s']}s | "
            f"infer={res['inference_s']}s | RTF={res['realtime_factor']}x"
        )
        print(res["text"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
