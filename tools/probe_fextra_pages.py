#!/usr/bin/env python3
import re
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}


def get(u: str) -> str:
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "ignore")


slugs = [
    "Sharp",
    "Mint-iature",
    "Moongaze",
    "Berry+Safe",
    "Invigorating",
    "Sweetheart",
    "Analeptic",
    "Balancing",
    "Spud-luck",
    "Pinea-full",
    "Blastslash",
    "Super+Bestnut",
    "Magnaroar",
    "Hide-and-Seek",
]
for slug in slugs:
    url = f"https://monsterhunterrise.wiki.fextralife.com/{slug}"
    try:
        html = get(url)
        imgs = re.findall(
            r"https://static\d*\.fextralifeimages\.com/file/monsterhunterrise/[^\s\"<>]+?\.png",
            html,
            flags=re.I,
        )
        imgs = [i for i in dict.fromkeys(imgs) if "dango" in i.lower() or "guide" in i.lower()]
        print(slug, "->", len(imgs))
        for i in imgs[:4]:
            print("   ", i)
    except Exception as e:
        print(slug, "ERR", e)
