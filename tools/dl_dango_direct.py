#!/usr/bin/env python3
"""Direct-download Fextralife dango guide images by English food slug."""
from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "static" / "img" / "dangos"
DATA = ROOT / "data" / "dangos.json"

# English food name -> our id (from Kiranico pairing)
EN_TO_ID = {
    "Berry Safe": "asegurado",
    "Magnaroar": "valor",
    "Super Bestnut": "defensor-a",
    "Analeptic": "medico-a",
    "Mint-iature": "refuerzo",
    "Invigorating": "luchador",
    "Spud-luck": "debilitador",
    "Magnacrisp": "adrenalina",
    "Sharp": "pulidor",
    "Pinea-full": "gloton",
    "Very Hap-peanut": "currante",
    "Sweetheart": "lanzador",
    "Blastslash": "piro",
    "Cacaoutstanding": "inmunizador",
    "Balancing": "equilibrio",
    "Gooey Chewy": "volante",
    "Buddy Bond": "conector",
    "Hide-and-Seek": "superrecuper",
    "Chirp Chirp": "reclamo",
    "Bee-utiful": "recolector",
    "The Kamura": "calculador",
    "Moongaze": "revitalizador",
    "Hot-to-Trot": "cazador",
    "Dizzybloom": "bateador",
}

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Referer": "https://monsterhunterrise.wiki.fextralife.com/Tea+Shop",
    "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
}


def slug(name: str) -> str:
    s = name.lower().replace("'", "").replace(".", "")
    import re

    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def try_url(url: str) -> bytes | None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read()
        if len(data) < 500 or data[:1] == b"<":
            return None
        return data
    except Exception:
        return None


def main() -> None:
    # Fextralife stores images under hashed folders; but sometimes also flat guide names.
    # Pattern observed: .../{hash}/{hash}/name-dango-monster-hunter-rise-wiki-guide.png
    # We'll scrape tea shop again carefully with delay, extract ALL image URLs, then match.

    tea_url = "https://monsterhunterrise.wiki.fextralife.com/Tea+Shop"
    req = urllib.request.Request(tea_url, headers={**UA, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=40) as r:
        html = r.read().decode("utf-8", "ignore")

    import re

    urls = sorted(
        set(
            re.findall(
                r"https://static\d*\.fextralifeimages\.com/file/monsterhunterrise/[^\s\"'<>]+?\.(?:png|jpg|webp)",
                html,
                flags=re.I,
            )
        )
    )
    print("all images on tea shop", len(urls))
    for u in urls:
        print(Path(u).name)

    # Also reconstruct likely filenames and search inside page as substrings
    dangos = json.loads(DATA.read_text(encoding="utf-8"))
    matched = 0

    # Download every image that looks like a dango/guide icon and index by filename stem
    index = {}
    for url in urls:
        name = Path(url.split("?")[0]).name.lower()
        if "dango" not in name and "guide" not in name:
            continue
        time.sleep(0.2)
        blob = try_url(url)
        if not blob:
            continue
        index[name] = blob
        print("got", name, len(blob))

    for en, did in EN_TO_ID.items():
        s = slug(en)
        candidates = [
            f"{s}-dango-monster-hunter-rise-wiki-guide.png",
            f"{s}-monster-hunter-rise-wiki-guide.png",
            f"{s}-dango.png",
        ]
        # also try without vowels quirks
        blob = None
        fname = None
        for c in candidates:
            if c in index:
                blob = index[c]
                fname = c
                break
        if not blob:
            for name, b in index.items():
                if s in name:
                    blob = b
                    fname = name
                    break
        if not blob:
            # last resort: try direct CDN guess with empty hash folders won't work
            print("missing", en, s)
            continue
        dest = IMG / f"{did}.png"
        dest.write_bytes(blob)
        for d in dangos["catalog"]:
            if d["id"] == did:
                d["icon"] = f"/img/dangos/{did}.png"
                d["name_en_food"] = en
        matched += 1
        print("mapped", en, "->", did, "via", fname)

    DATA.write_text(json.dumps(dangos, ensure_ascii=False, indent=2), encoding="utf-8")
    print("matched", matched)


if __name__ == "__main__":
    main()
