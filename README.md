# Animal Friends (PWA)

Tap an animal: it plays its sound and zooms in slowly. 18 animals, no scrolling, works offline once installed.
Works immediately with emoji + synthesised sounds; `fetch_media.py` upgrades it to real photos and recordings.

## 1. Get real photos + sounds (run once, needs internet)
    python3 scripts/fetch_media.py        # install ffmpeg first so sounds convert to mp3 (iPhone-safe)
Review the files in `media/` and `CREDITS.md`. Wrong animal? Delete that file and its entry in `media/manifest.json`,
then `python3 scripts/fetch_media.py --only cow --force`. Edit search words in `animals.json` (`sq` = sound query).

## 2. Host on GitHub Pages
Create a repo, push everything, then Settings > Pages > Source: **GitHub Actions**. The included workflow deploys on every push to `main`.
Site URL: `https://YOUR-USER.github.io/REPO/`

## 3. Install
Android/Chrome: menu > Install app. iPhone/Safari: Share > Add to Home Screen.

## Updating
Change any file, then bump `CACHE` in `sw.js` (e.g. `v2`) or phones keep the old version.

## Using your own downloaded files
Put them in `incoming/` named by animal id (`cow.jpg`, `cow.wav`, `dog2.png` ...), then:
    python3 scripts/prepare_media.py
It resizes photos, converts sounds to short, volume-matched mp3s, rebuilds `media/manifest.json` and bumps the cache version.
