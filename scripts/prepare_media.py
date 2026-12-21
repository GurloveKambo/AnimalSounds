#!/usr/bin/env python3
"""Turn your own downloaded files into app-ready media.
Drop files in incoming/ named after the animal id: cow.png, cow.wav, dog2.jpeg, cat.m4a ...
(the first run of letters in the name is the id: cow1.jpg -> cow). Then run: python3 scripts/prepare_media.py
Needs: pip install pillow (photos) and ffmpeg on PATH (sounds)."""
import json, re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
IMG = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp", ".tif", ".tiff", ".gif"}
SND = {".mp3", ".wav", ".ogg", ".oga", ".m4a", ".aac", ".flac", ".opus", ".aif", ".aiff"}
ids = [a["id"] for a in json.load(open(ROOT / "animals.json", encoding="utf-8"))]
ff = shutil.which("ffmpeg")
try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None
(ROOT / "media/photos").mkdir(parents=True, exist_ok=True); (ROOT / "media/sounds").mkdir(parents=True, exist_ok=True)

def animal(p):
    m = re.match(r"[a-z]+", p.stem.lower())
    return m.group(0) if m and m.group(0) in ids else None

seen = {}
for p in sorted((ROOT / "incoming").glob("*")):
    if p.name.startswith(".") or not p.is_file(): continue
    a, ext = animal(p), p.suffix.lower()
    if not a: print(f"SKIP  {p.name}: name must start with one of the animal ids"); continue
    kind = "photo" if ext in IMG else "sound" if ext in SND else None
    if not kind: print(f"SKIP  {p.name}: unsupported type"); continue
    if (a, kind) in seen: print(f"SKIP  {p.name}: already used {seen[(a, kind)]} for {a} {kind}"); continue
    seen[(a, kind)] = p.name
    if kind == "photo":
        if Image is None: print("ERROR pillow missing: pip install pillow"); continue
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            if min(im.size) < 500: print(f"WARN  {p.name}: small ({im.width}x{im.height}), may look blurry")
            im.thumbnail((900, 900)); im.save(ROOT / f"media/photos/{a}.jpg", quality=82, optimize=True)
            print(f"OK    {p.name} -> media/photos/{a}.jpg")
        except Exception as e: print(f"ERROR {p.name}: {e}")
    else:
        if not ff: print("ERROR ffmpeg not found; install it to convert sounds"); continue
        r = subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(p), "-t", "4", "-af",
            "loudnorm=I=-20:TP=-3,afade=t=out:st=3:d=1", "-ar", "44100", "-ac", "1", "-b:a", "96k",
            str(ROOT / f"media/sounds/{a}.mp3")])
        print(("OK    " if r.returncode == 0 else "ERROR ") + f"{p.name} -> media/sounds/{a}.mp3")

manifest, missing = {}, []
for i in ids:
    e = {}
    if (ROOT / f"media/photos/{i}.jpg").exists(): e["photo"] = f"media/photos/{i}.jpg"
    if (ROOT / f"media/sounds/{i}.mp3").exists(): e["sound"] = f"media/sounds/{i}.mp3"
    if e: manifest[i] = e
    for k in ("photo", "sound"):
        if k not in e: missing.append(f"{i} {k}")
(ROOT / "media/manifest.json").write_text(json.dumps(manifest, indent=1))
sw = (ROOT / "sw.js").read_text(); m = re.search(r"animal-friends-v(\d+)", sw)
if m: (ROOT / "sw.js").write_text(sw.replace(m.group(0), f"animal-friends-v{int(m.group(1)) + 1}", 1)); print(f"sw.js cache -> v{int(m.group(1)) + 1}")
print(f"\nManifest: {len(manifest)} animals have media.")
print("Missing (emoji / synth sound used): " + (", ".join(missing) or "none"))
print("Now record licences/credits for each file in CREDITS.md, then commit and push.")
