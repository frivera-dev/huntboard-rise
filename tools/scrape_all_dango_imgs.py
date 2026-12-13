#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "static" / "img" / "dangos"
DATA = ROOT / "data" / "dangos.json"

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
}

PAGES = [
    "https://monsterhunterrise.wiki.fextralife.com/Tea+Shop",
    "https://monsterhunterrise.wiki.fextralife.com/Dango",
    "https://monsterhunterrise.wiki.fextralife.com/Canteen",
    "https://monsterhunterrise.wiki.fextralife.com/Dango+Skills",
]

EN_TO_ID = {
    "berry-safe": "asegurado",
    "magnaroar": "valor",
    "super-bestnut": "defensor-a",
    "bestnut": "defensor-a",
    "analeptic": "medico-a",
    "medicinal": "medico-a",
    "mint-iature": "refuerzo",
    "invigorating": "luchador",
    "spud-luck": "debilitador",
    "magnacrisp": "adrenalina",
    "sharp": "pulidor",
    "pinea-full": "gloton",
    "very-hap-peanut": "currante",
    "hap-peanut": "currante",
    "sweetheart": "lanzador",
    "blastslash": "piro",
    "cacaoutstanding": "inmunizador",
    "balancing": "equilibrio",
    "gooey-chewy": "volante",
    "gooey": "volante",
    "buddy-bond": "conector",
    "hide-and-seek": "superrecuper",
    "hide": "superrecuper",
    "chirp-chirp": "reclamo",
    "bee-utiful": "recolector",
    "the-kamura": "calculador",
    "kamura": "calculador",
    "moongaze": "revitalizador",
    "hot-to-trot": "cazador",
    "dizzybloom": "bateador",
}


def fetch(url: str) -> str | None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.read().decode("utf-8", "ignore")
    except Exception as e:
        print("page fail", url, e)
        return None


def fetch_bin(url: str) -> bytes | None:
    try:
        req = urllib.request.Request(
            url,
            headers={
                **UA,
                "Accept": "image/*,*/*",
                "Referer": "https://monsterhunterrise.wiki.fextralife.com/Tea+Shop",
            },
        )
        with urllib.request.urlopen(req, timeout=40) as r:
            data = r.read()
        if len(data) < 500 or data[:1] == b"<":
            return None
        return data
    except Exception as e:
        print("img fail", Path(url).name, e)
        return None


def main() -> None:
    all_urls = set()
    for page in PAGES:
        html = fetch(page)
        time.sleep(0.5)
        if not html:
            continue
        found = re.findall(
            r"https://static\d*\.fextralifeimages\.com/file/monsterhunterrise/[^\s\"'<>]+?\.(?:png|jpg|webp)",
            html,
            flags=re.I,
        )
        print(page, "->", len(found))
        all_urls.update(found)

    print("unique urls", len(all_urls))
    dangos = json.loads(DATA.read_text(encoding="utf-8"))
    by_id = {d["id"]: d for d in dangos["catalog"]}
    matched = set()

    for url in sorted(all_urls):
        name = Path(url.split("?")[0]).name.lower()
        if "dango" not in name:
            continue
        stem = name.replace("-dango-monster-hunter-rise-wiki-guide.png", "")
        stem = stem.replace("-monster-hunter-rise-wiki-guide.png", "")
        stem = re.sub(r"-dango$", "", stem)
        did = None
        for key, val in EN_TO_ID.items():
            if key in stem or stem in key:
                did = val
                break
        print("consider", stem, "->", did)
        if not did or did in matched:
            continue
        blob = fetch_bin(url)
        time.sleep(0.25)
        if not blob:
            continue
        dest = IMG / f"{did}.png"
        dest.write_bytes(blob)
        by_id[did]["icon"] = f"/img/dangos/{did}.png"
        matched.add(did)
        print("OK", did, stem, len(blob))

    DATA.write_text(json.dumps(dangos, ensure_ascii=False, indent=2), encoding="utf-8")
    print("matched", len(matched), "/", len(by_id))
    missing = [d["name_es"] for d in dangos["catalog"] if d["id"] not in matched]
    print("missing", missing)


if __name__ == "__main__":
    main()
