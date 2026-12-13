#!/usr/bin/env python3
"""Download real MH Rise meal/dango icons from Fextralife Tea Shop."""
from __future__ import annotations

import json
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "static" / "img" / "dangos"
DATA = ROOT / "data" / "dangos.json"
IMG.mkdir(parents=True, exist_ok=True)

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36",
    "Referer": "https://monsterhunterrise.wiki.fextralife.com/Tea+Shop",
}

# English food -> catalog id
MAP = {
    "berry_safe": "asegurado",
    "magnaroar": "valor",
    "super_bestnut": "defensor-a",
    "analeptic": "medico-a",
    "mint_iature": "refuerzo",
    "invigorating": "luchador",
    "spud_luck": "debilitador",
    "magnacrisp": "adrenalina",
    "sharp": "pulidor",
    "pinea_full": "gloton",
    "very_happeanut": "currante",
    "sweetheart": "lanzador",
    "blastslash": "piro",
    "cacaoutstanding": "inmunizador",
    "balancing": "equilibrio",
    "gooey": "volante",
    "buddy": "conector",  # Buddy's treat / Buddy Bond variants
    "hide": "superrecuper",
    "chirp_chirp": "reclamo",
    "bee-utiful": "recolector",
    "bee_utiful": "recolector",
    "the_kamura": "calculador",
    "moongaze": "revitalizador",
    "dizzybloom": "bateador",
    # Hot-to-Trot / Quemalenguas may appear as spicejolt etc - skip if missing
}


def main() -> None:
    req = urllib.request.Request(
        "https://monsterhunterrise.wiki.fextralife.com/Tea+Shop",
        headers={**UA, "Accept": "text/html"},
    )
    with urllib.request.urlopen(req, timeout=40) as r:
        html = r.read().decode("utf-8", "ignore")

    urls = sorted(
        set(
            re.findall(
                r"https://static\d*\.fextralifeimages\.com/file/monsterhunterrise/[^\s\"'<>]+?\.(?:png|jpg|webp)",
                html,
                flags=re.I,
            )
        )
    )

    dangos = json.loads(DATA.read_text(encoding="utf-8"))
    by_id = {d["id"]: d for d in dangos["catalog"]}
    matched = set()

    from urllib.parse import unquote

    for url in urls:
        fname = Path(unquote(url.split("?")[0])).name.lower()
        key = fname
        for noise in (
            "_meals_mhr_wiki_guide.png",
            "_safe_meals_mhr_wiki_guide.png",
            "_meals_monster_hunter_rise_wiki_guide.png",
            "-dango-monster-hunter-rise-wiki-guide.png",
            "-monster-hunter-rise-wiki-guide.png",
            ".png",
        ):
            key = key.replace(noise, "")
        key = key.replace("-", "_")

        did = None
        for stem, vid in MAP.items():
            stem_n = stem.replace("-", "_")
            if stem_n in key or key in stem_n:
                did = vid
                break
        if not did or did in matched:
            continue

        try:
            req_i = urllib.request.Request(url, headers={**UA, "Accept": "image/*,*/*"})
            with urllib.request.urlopen(req_i, timeout=30) as ri:
                blob = ri.read()
        except Exception as e:
            print("fail", fname, e)
            continue
        if len(blob) < 500 or blob[:1] == b"<":
            print("bad", fname)
            continue

        dest = IMG / f"{did}.png"
        dest.write_bytes(blob)
        by_id[did]["icon"] = f"/img/dangos/{did}.png"
        matched.add(did)
        print("OK", did, "<=", fname, len(blob))
        time.sleep(0.15)

    # Quemalenguas / Hot-to-Trot — try spice names if present
    if "cazador" not in matched:
        for url in urls:
            fn = Path(url.split("?")[0]).name.lower()
            if "spicejolt" in fn or "hot" in fn and "trot" in fn:
                try:
                    req_i = urllib.request.Request(url, headers={**UA, "Accept": "image/*,*/*"})
                    with urllib.request.urlopen(req_i, timeout=30) as ri:
                        blob = ri.read()
                    if len(blob) > 500:
                        (IMG / "cazador.png").write_bytes(blob)
                        by_id["cazador"]["icon"] = "/img/dangos/cazador.png"
                        matched.add("cazador")
                        print("OK cazador <=", fn)
                        break
                except Exception:
                    pass

    DATA.write_text(json.dumps(dangos, ensure_ascii=False, indent=2), encoding="utf-8")
    print("matched", len(matched), "/", len(by_id))
    print("missing", [d["name_es"] for d in dangos["catalog"] if d["id"] not in matched])


if __name__ == "__main__":
    main()
