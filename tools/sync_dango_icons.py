#!/usr/bin/env python3
"""Sync official ES dango names + real Fextralife icons."""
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
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
}


def get(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", errors="ignore")


def get_bytes(url: str) -> bytes | None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=40) as r:
            data = r.read()
        if len(data) < 400 or data[:15].lower().startswith(b"<!doctype"):
            return None
        return data
    except Exception as e:
        print("dl fail", url, e)
        return None


def table_names(html: str) -> list[str]:
    # Kiranico first column food names
    names = re.findall(
        r'<td[^>]*class="[^"]*px-2[^"]*"[^>]*>\s*([^<]+?)\s*</td>',
        html,
    )
    # Keep odd/first of each row roughly — filter short junk
    clean = []
    for n in names:
        n = re.sub(r"\s+", " ", n).strip()
        if not n or n.startswith("Dango ") or len(n) > 40:
            continue
        if n not in clean:
            clean.append(n)
    return clean


def main() -> None:
    en_html = get("https://mhrise.kiranico.com/data/dangos")
    es_html = get("https://mhrise.kiranico.com/es/data/dangos")
    en_names = table_names(en_html)
    es_names = table_names(es_html)
    print("en", len(en_names), "es", len(es_names))
    print("en sample", en_names[:8])
    print("es sample", es_names[:8])

    # Pair by index if same length
    pairs = []
    if len(en_names) == len(es_names):
        pairs = list(zip(en_names, es_names))
    else:
        # fallback zip min
        pairs = list(zip(en_names, es_names))
    en_to_es = {a: b for a, b in pairs}
    print("pairs", len(pairs))

    # Our needed Spanish foods from current catalog
    dangos = json.loads(DATA.read_text(encoding="utf-8"))
    needed_es = {d["name_es"]: d for d in dangos["catalog"]}

    # Build EN food for each needed ES
    es_to_en = {es: en for en, es in en_to_es.items()}
    for es in needed_es:
        print("need", es, "->", es_to_en.get(es, "?"))

    # Scrape fextralife tea shop for all dango pngs
    tea = get("https://monsterhunterrise.wiki.fextralife.com/Tea+Shop")
    urls = sorted(
        set(
            re.findall(
                r'https://static\d*\.fextralifeimages\.com/file/monsterhunterrise/[^\s\"<>]+?\.png',
                tea,
                flags=re.I,
            )
        )
    )
    dango_urls = [u for u in urls if "dango" in u.lower()]
    print("fextra dango imgs", len(dango_urls))

    def slugify_food(name: str) -> list[str]:
        s = name.lower().strip()
        s = s.replace("'", "").replace(".", "")
        variants = [
            re.sub(r"[^a-z0-9]+", "-", s).strip("-"),
            re.sub(r"[^a-z0-9]+", "", s),
        ]
        return variants

    # Download all fextra dango imgs into cache
    cache = {}
    for url in dango_urls:
        fname = Path(url.split("?")[0]).name.lower()
        blob = get_bytes(url)
        if not blob:
            continue
        cache[fname] = blob
        (IMG / f"_cache_{fname}").write_bytes(blob)

    matched = 0
    for d in dangos["catalog"]:
        es = d["name_es"]
        en = es_to_en.get(es)
        candidates = []
        if en:
            candidates += slugify_food(en)
        candidates += slugify_food(es)
        # also skill hint
        chosen = None
        for cand in candidates:
            for fname, blob in cache.items():
                base = fname.replace("-dango-monster-hunter-rise-wiki-guide.png", "")
                base = base.replace("-monster-hunter-rise-wiki-guide.png", "")
                if cand and (cand in base or base in cand):
                    chosen = (fname, blob)
                    break
            if chosen:
                break
        if not chosen:
            print("NO ICON", es, en)
            continue
        dest = IMG / f"{d['id']}.png"
        dest.write_bytes(chosen[1])
        d["icon"] = f"/img/dangos/{d['id']}.png"
        matched += 1
        print("OK", es, "<=", chosen[0])

    DATA.write_text(json.dumps(dangos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"done matched={matched}/{len(dangos['catalog'])}")


if __name__ == "__main__":
    main()
