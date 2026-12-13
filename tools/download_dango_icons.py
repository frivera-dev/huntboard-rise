#!/usr/bin/env python3
"""Download real MH Rise dango icons from public wiki/CDN mirrors."""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "static" / "img" / "dangos"
DATA = ROOT / "data" / "dangos.json"
IMG.mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "Mozilla/5.0 Huntboard/1.0"}


def get(url: str) -> bytes | None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read()
        if len(data) < 300:
            return None
        if data[:1] in (b"{", b"<") and b"not_found" in data[:200]:
            return None
        return data
    except Exception as e:
        print("fail", url, e)
        return None


def main() -> None:
    # Fextralife tea shop often hosts item images
    tea = get("https://monsterhunterrise.wiki.fextralife.com/Tea+Shop")
    urls = []
    if tea:
        text = tea.decode("utf-8", errors="ignore")
        urls = re.findall(
            r'https?://[^\"\'\s]+(?:dango|Dango|odango)[^\"\'\s]+\.(?:png|jpg|webp)',
            text,
            flags=re.I,
        )
        urls += re.findall(
            r'/file/Monster-Hunter-Rise/[^\"\']+\.(?:png|jpg|webp)',
            text,
            flags=re.I,
        )
        print("fextra urls", len(urls))
        for u in urls[:20]:
            print(" ", u)

    # Monster Hunter Wiki category search via Special:MediaSearch is heavy;
    # try known dango icon naming conventions on the wiki.
    colors = [
        "Pink", "Red", "Orange", "Yellow", "Green", "Blue", "Purple",
        "White", "Brown", "Light Blue", "Dark Blue", "Gray",
    ]
    wiki_hits = {}
    for color in colors:
        for prefix in ("MHRise", "MHRS"):
            for sep in ("-", "_"):
                name = f"{prefix}{sep}Dango{sep}Icon{sep}{color.replace(' ', '_')}.png"
                # mediawiki thumb path guess is unreliable; use Special:FilePath redirect
                url = f"https://www.monsterhunterwiki.org/wiki/Special:FilePath/{name}"
                data = get(url)
                if data and data[:8] != b"<!DOCTYPE" and data[:1] != b"<":
                    wiki_hits[color] = data
                    print("wiki hit", name, len(data))
                    break
            if color in wiki_hits:
                break

    # If wiki hits exist, map our dangos to colors
    color_map = {
        "asegurado": "Pink",
        "valor": "Purple",
        "defensor-a": "Yellow",
        "medico-a": "Green",
        "refuerzo": "Light Blue",
        "luchador": "Orange",
        "debilitador": "Brown",
        "adrenalina": "Red",
        "pulidor": "White",
        "gloton": "Yellow",
        "currante": "Orange",
        "lanzador": "Pink",
        "piro": "Orange",
        "inmunizador": "Brown",
        "equilibrio": "Green",
        "volante": "Blue",
        "conector": "Pink",
        "superrecuper": "White",
        "reclamo": "Green",
        "recolector": "Yellow",
        "calculador": "Blue",
        "revitalizador": "Purple",
        "cazador": "Red",
        "bateador": "Orange",
    }

    dangos = json.loads(DATA.read_text(encoding="utf-8"))
    updated = 0
    for item in dangos["catalog"]:
        did = item["id"]
        color = color_map.get(did, "Orange")
        blob = wiki_hits.get(color)
        if blob:
            dest = IMG / f"{did}.png"
            dest.write_bytes(blob)
            item["icon"] = f"/img/dangos/{did}.png"
            updated += 1
        else:
            # keep svg
            item["icon"] = item.get("icon") or f"/img/dangos/{did}.svg"

    DATA.write_text(json.dumps(dangos, ensure_ascii=False, indent=2), encoding="utf-8")
    print("updated icons", updated, "/", len(dangos["catalog"]))


if __name__ == "__main__":
    main()
