#!/usr/bin/env python3
"""Download real dango images from Fextralife and map to Spanish food names."""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "static" / "img" / "dangos"
DATA = ROOT / "data" / "dangos.json"
IMG.mkdir(parents=True, exist_ok=True)

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,image/avif,image/webp,*/*",
}

# Our catalog id → English food slug used by Fextralife filenames
# Filenames look like: sharp-dango-monster-hunter-rise-wiki-guide.png
ID_TO_EN_SLUG = {
    "asegurado": ["laviandra", "wealth", "insured", "strawberry", "buddy"],  # De fresa
    "valor": ["magnamalo", "malignant", "moxie"],
    "defensor-a": ["super-bestnut", "bestnut"],
    "medico-a": ["analeptic", "medicinal"],
    "refuerzo": ["mint-iature", "miniature", "mint"],
    "luchador": ["invigorating"],
    "debilitador": ["spud-luck", "spud"],
    "adrenalina": ["magnamalo"],
    "pulidor": ["sharp", "blastslash"],
    "gloton": ["pinea-full", "pineafull", "pinea"],
    "currante": ["rich", "peanut", "premium"],
    "lanzador": ["sweetheart", "secretheart", "amble"],
    "piro": ["blastslash", "fruitflash", "chispas"],
    "inmunizador": ["cacaoutstanding", "cacao"],
    "equilibrio": ["balancing", "centering"],
    "volante": ["gooey", "amble"],
    "conector": ["careless", "carelesss", "easy-breezy"],
    "superrecuper": ["hide", "hide-and-seek"],
    "reclamo": ["bird", "chirp"],
    "recolector": ["honeyed", "meloso"],
    "calculador": ["kamura"],
    "revitalizador": ["moongaze", "lunar"],
    "cazador": ["spicy", "tongue"],
    "bateador": ["dizzybloom", "dizzy"],
}


def fetch(url: str) -> bytes | None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()
    except Exception as e:
        print("GET fail", url, e)
        return None


def main() -> None:
    tea = fetch("https://monsterhunterrise.wiki.fextralife.com/Tea+Shop")
    if not tea:
        raise SystemExit("no tea shop page")
    html = tea.decode("utf-8", errors="ignore")
    urls = sorted(
        set(
            re.findall(
                r'https://static\d*\.fextralifeimages\.com/file/monsterhunterrise/[^\"\s>]+\.png',
                html,
                flags=re.I,
            )
        )
    )
    # also relative
    for rel in re.findall(r'/file/monsterhunterrise/[^\"\s>]+\.png', html, flags=re.I):
        urls.append("https://static0.fextralifeimages.com" + rel)
    urls = sorted(set(urls))
    print("total png urls", len(urls))
    for u in urls:
        if "dango" in u.lower():
            print(" ", Path(u).name)

    dango_urls = [u for u in urls if "dango" in u.lower()]
    # download all dango images keyed by slug
    slug_to_file = {}
    for url in dango_urls:
        name = Path(url.split("?")[0]).name.lower()
        slug = name.replace("-dango-monster-hunter-rise-wiki-guide.png", "")
        slug = slug.replace("_dango_monster_hunter_rise_wiki_guide.png", "")
        data = fetch(url)
        if not data or data[:3] == b"<!" or len(data) < 500:
            print("skip", name)
            continue
        dest = IMG / f"_fextra_{slug}.png"
        dest.write_bytes(data)
        slug_to_file[slug] = dest
        print("saved", slug, len(data))

    # follow individual food pages linked from tea shop for more icons
    food_links = re.findall(r'href="(/[^\"#]+)"[^>]*>\s*([^<]*Dango[^<]*)<', html, flags=re.I)
    food_links += re.findall(r'href="(https://monsterhunterrise\.wiki\.fextralife\.com/[^\"#]+)"', html)
    print("food links sample", len(food_links))

    dangos = json.loads(DATA.read_text(encoding="utf-8"))
    matched = 0
    for item in dangos["catalog"]:
        did = item["id"]
        guesses = ID_TO_EN_SLUG.get(did, [])
        chosen = None
        for g in guesses:
            g = g.lower()
            for slug, path in slug_to_file.items():
                if g in slug or slug in g:
                    chosen = path
                    break
            if chosen:
                break
        if not chosen:
            # fuzzy: first word of Spanish name transliteration not available — keep svg
            continue
        final = IMG / f"{did}.png"
        final.write_bytes(chosen.read_bytes())
        item["icon"] = f"/img/dangos/{did}.png"
        matched += 1
        print("map", did, "<-", chosen.name)

    DATA.write_text(json.dumps(dangos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"matched {matched}/{len(dangos['catalog'])}")


if __name__ == "__main__":
    main()
