#!/usr/bin/env python3
import re
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 Chrome/122"}
url = "https://monsterhunterrise.wiki.fextralife.com/Tea+Shop"
req = urllib.request.Request(url, headers=UA)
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
for u in urls:
    print(Path(u).name)
print("TOTAL", len(urls))
