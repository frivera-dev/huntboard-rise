#!/usr/bin/env python3
import json
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "data" / "loadouts.json"
data = json.loads(p.read_text(encoding="utf-8"))

for L in data["loadouts"]:
    for piece in [L["weapon"], *L["pieces"], L["charm"]]:
        name = piece.get("name") or ""
        slot = piece.get("slot")
        if slot == "weapon":
            rarity = int(piece.get("rarity") or 10)
        elif slot == "charm":
            rarity = int(piece.get("rarity") or 8)
        elif any(x in name for x in ("Malzeno", "Kaiser", "Lunagaron")):
            rarity = 10
        else:
            rarity = int(piece.get("rarity") or 9)
        piece["rarity"] = rarity
        piece["rango"] = f"R{rarity}"
        piece.setdefault("color", "#9a8b78")
        piece.setdefault("color_label", "Color forja")

p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
for L in data["loadouts"]:
    print("==", L["id"])
    for piece in [L["weapon"], *L["pieces"], L["charm"]]:
        print(piece["slot"], piece["rango"], piece["color_label"], piece["color"])
