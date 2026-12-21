#!/usr/bin/env python3
"""Fetch animal photos + sounds from Wikimedia Commons into media/.
Only CC0 / public domain (preferred) or CC BY / CC BY-SA files are used.
Credits are written to CREDITS.md. Run: python3 scripts/fetch_media.py [--only cow,dog] [--force]
Needs internet. ffmpeg (optional) converts sounds to short mp3s, which iPhones can play."""
import argparse, html, json, re, shutil, subprocess, sys, tempfile, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://commons.wikimedia.org/w/api.php"
UA = "AnimalFriendsPWA/1.0 (personal kids app; https://github.com/YOUR-USER/animal-friends)"
SOUND_MIMES = {"audio/ogg", "application/ogg", "audio/mpeg", "audio/wav", "audio/x-wav", "audio/flac"}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()

def search(q, kind):
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 30,
         "gsrsearch": f"{q} filetype:{kind}", "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata",
         "iiurlwidth": 800}
    d = json.loads(get(API + "?" + urllib.parse.urlencode(p)))
    pages = list(d.get("query", {}).get("pages", {}).values())
    return sorted(pages, key=lambda x: x.get("index", 999))

def meta(ii, k):
    return re.sub(r"<[^>]+>", "", html.unescape(ii.get("extmetadata", {}).get(k, {}).get("value", ""))).strip()

def tier(ii):
    lic = meta(ii, "LicenseShortName").lower()
    if lic.startswith(("cc0", "public domain", "pd")) or lic == "cc-zero":
        return 0
    if lic.startswith(("cc by", "cc-by")) and "nc" not in lic and "nd" not in lic:
        return 1
    return None

def pick(q, kind):
    best = None
    for pg in search(q, kind):
        ii = (pg.get("imageinfo") or [None])[0]
        if not ii: continue
        t = tier(ii)
        if t is None: continue
        if kind == "bitmap" and not (ii["mime"] == "image/jpeg" and ii["width"] >= 800 and ii["height"] >= 600): continue
        if kind == "audio" and not (ii["mime"] in SOUND_MIMES and ii["size"] < 8_000_000): continue
        key = (t, pg.get("index", 999))
        if best is None or key < best[0]:
            best = (key, pg, ii)
    return best

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=""); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    only = {x for x in a.only.split(",") if x}
    animals = json.load(open(ROOT / "animals.json", encoding="utf-8"))
    mf_path = ROOT / "media" / "manifest.json"
    manifest = json.load(open(mf_path)) if mf_path.exists() else {}
    credits = {}
    cr_path = ROOT / "media" / "credits.json"
    if cr_path.exists(): credits = json.load(open(cr_path))
    ff = shutil.which("ffmpeg")
    if not ff: print("NOTE: ffmpeg not found - sounds stay in original format (may not play on iPhone).")
    for an in animals:
        i = an["id"]
        if only and i not in only: continue
        manifest.setdefault(i, {})
        for kind, q in (("bitmap", an["name"].lower() + " animal"), ("audio", an["sq"])):
            slot = "photo" if kind == "bitmap" else "sound"
            if slot in manifest[i] and not a.force: continue
            try:
                r = pick(q, kind)
            except Exception as e:
                print(f"[{i}] {slot}: search failed: {e}"); continue
            if not r: print(f"[{i}] {slot}: nothing suitable found (using fallback)"); continue
            _, pg, ii = r
            try:
                if kind == "bitmap":
                    rel = f"media/photos/{i}.jpg"; (ROOT / rel).write_bytes(get(ii["thumburl"]))
                else:
                    ext = "." + ii["url"].rsplit(".", 1)[-1].lower()
                    tmp = Path(tempfile.mkdtemp()) / ("in" + ext); tmp.write_bytes(get(ii["url"]))
                    if ff:
                        rel = f"media/sounds/{i}.mp3"
                        subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(tmp), "-t", "4", "-af", "afade=t=out:st=3:d=1",
                                        "-ac", "1", "-b:a", "96k", str(ROOT / rel)], check=True)
                    else:
                        rel = f"media/sounds/{i}{ext}"; shutil.copy(tmp, ROOT / rel)
            except Exception as e:
                print(f"[{i}] {slot}: download failed: {e}"); continue
            manifest[i][slot] = rel
            credits[f"{i}/{slot}"] = {"title": pg["title"], "author": meta(ii, "Artist"), "license": meta(ii, "LicenseShortName"), "url": ii["descriptionurl"]}
            print(f"[{i}] {slot}: {pg['title']}  ({meta(ii, 'LicenseShortName')})")
    manifest = {k: v for k, v in manifest.items() if v}
    mf_path.write_text(json.dumps(manifest, indent=1)); cr_path.write_text(json.dumps(credits, indent=1))
    lines = ["# Media credits", "", "Photos and sounds from Wikimedia Commons. Check each page before publishing.", ""]
    for k, c in sorted(credits.items()):
        lines.append(f"- **{k}** - [{c['title']}]({c['url']}) - {c['author']} - {c['license']}")
    (ROOT / "CREDITS.md").write_text("\n".join(lines) + "\n")
    print("\nDone. Review media/ (wrong animal? delete the file + manifest entry and re-run with --only), then bump CACHE in sw.js and commit.")

if __name__ == "__main__":
    main()
