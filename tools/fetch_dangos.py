#!/usr/bin/env python3
"""Build official Spanish dangos catalog + download real icons from Kiranico CDN."""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "data" / "dangos.json"
IMG_DIR = ROOT / "static" / "img" / "dangos"
IMG_DIR.mkdir(parents=True, exist_ok=True)

# Food name (ES) → skill + effect + tags for our recommender
# Sourced from Kiranico ES /data/dangos
DANGOS = [
    {
        "id": "asegurado",
        "name": "Dango Insurance",
        "name_es": "De fresa",
        "skill_es": "Dango asegurado",
        "effect": "Evita que tu grupo sea penalizado la primera vez que se desmaye alguien.",
        "tags": ["safety", "duo", "hard", "elder", "sns", "db"],
        "priority": 10,
        "en_food": "Sweetheart-Insurance",  # Mint-iature is booster; De fresa is insurance
        "icon_guess": ["strawberry", "insurance", "assure"],
    },
    {
        "id": "valor",
        "name": "Dango Moxie",
        "name_es": "Malicioso",
        "skill_es": "Dango valor",
        "effect": "Evita perder el conocimiento una vez cuando el daño recibido exceda tu salud restante.",
        "tags": ["safety", "hard", "elder", "apex", "sns"],
        "priority": 9,
    },
    {
        "id": "defensor-a",
        "name": "Dango Defender (Hi)",
        "name_es": "De castaña y huevo",
        "skill_es": "Dango defensor (A)",
        "effect": "Alta posibilidad de reducir el daño recibido.",
        "tags": ["safety", "hard", "duo", "sns"],
        "priority": 8,
    },
    {
        "id": "medico-a",
        "name": "Dango Medic (Hi)",
        "name_es": "Estimulante",
        "skill_es": "Dango médico (A)",
        "effect": "Permite recuperar más salud al usar objetos curativos.",
        "tags": ["heal", "duo", "comfort", "sns"],
        "priority": 8,
    },
    {
        "id": "refuerzo",
        "name": "Dango Booster",
        "name_es": "Mentolado",
        "skill_es": "Dango refuerzo",
        "effect": "Aumento temporal de ataque/defensa al comer (una vez por misión) / prep de salida.",
        "tags": ["attack", "general", "sns", "db"],
        "priority": 7,
    },
    {
        "id": "luchador",
        "name": "Dango Fighter",
        "name_es": "Reconstituyente",
        "skill_es": "Dango luchador",
        "effect": "Baja el gasto de resistencia al esquivar, bloquear u otras acciones.",
        "tags": ["stamina", "sns", "db", "attack"],
        "priority": 7,
    },
    {
        "id": "debilitador",
        "name": "Dango Weakener",
        "name_es": "De patata",
        "skill_es": "Dango debilitador",
        "effect": "Hace más probable que los monstruos grandes de la misión sean más débiles.",
        "tags": ["attack", "multi", "farm", "db"],
        "priority": 8,
    },
    {
        "id": "adrenalina",
        "name": "Dango Adrenaline",
        "name_es": "Magnamalo",
        "skill_es": "Dango adrenalina",
        "effect": "Aumenta mucho el ataque cuando la salud está muy baja.",
        "tags": ["attack", "risky", "db"],
        "priority": 4,
    },
    {
        "id": "pulidor",
        "name": "Dango Polisher",
        "name_es": "Fiero",
        "skill_es": "Dango pulidor",
        "effect": "Acelera el afilado de armas.",
        "tags": ["sharpness", "db", "sns"],
        "priority": 7,
    },
    {
        "id": "gloton",
        "name": "Dango Glutton",
        "name_es": "De piña",
        "skill_es": "Dango glotón",
        "effect": "Reduce el consumo de resistencia durante un tiempo si se come.",
        "tags": ["stamina", "db", "comfort"],
        "priority": 6,
    },
    {
        "id": "currante",
        "name": "Dango Celebratory",
        "name_es": "De cacahuete prémium",
        "skill_es": "Dango currante",
        "effect": "Aumenta los objetos de recompensa al final de la misión.",
        "tags": ["farm", "rewards", "capture"],
        "priority": 6,
    },
    {
        "id": "lanzador",
        "name": "Dango Hurler",
        "name_es": "Amorcito",
        "skill_es": "Dango lanzador",
        "effect": "Aumenta el daño causado por los kunai / herramientas de lanzamiento.",
        "tags": ["capture", "tools", "duo", "sns"],
        "priority": 6,
    },
    {
        "id": "piro",
        "name": "Dango Bombardier",
        "name_es": "Chispas",
        "skill_es": "Dango piro",
        "effect": "Mejora bombas de barril grandes a megabombas.",
        "tags": ["bombs", "sleep", "farm"],
        "priority": 4,
    },
    {
        "id": "inmunizador",
        "name": "Dango Immunizer",
        "name_es": "De cacao",
        "skill_es": "Dango inmunizador",
        "effect": "Recupera antes de las plagas / ayuda vs blights.",
        "tags": ["blight", "comfort", "elemental"],
        "priority": 6,
    },
    {
        "id": "equilibrio",
        "name": "Dango Feet",
        "name_es": "Equilibrado",
        "skill_es": "Dango equilibrio",
        "effect": "Evita que puedan derribarte y te caigas al suelo.",
        "tags": ["mobility", "map", "safety"],
        "priority": 3,
    },
    {
        "id": "volante",
        "name": "Dango Flyer",
        "name_es": "Chiclejoso",
        "skill_es": "Dango volante",
        "effect": "Aumenta el tiempo de parada en el aire.",
        "tags": ["mobility", "wirebug"],
        "priority": 4,
    },
    {
        "id": "conector",
        "name": "Dango Connector",
        "name_es": "Creavínculos",
        "skill_es": "Dango conector",
        "effect": "Chocar los cinco o pedir pata mejora la defensa y el camarada.",
        "tags": ["wirebug", "duo", "sns", "db"],
        "priority": 5,
    },
    {
        "id": "superrecuper",
        "name": "Super Recovery Dango",
        "name_es": "Escondite",
        "skill_es": "Dango superrecuper.",
        "effect": "Repone salud poco a poco si no te descubre un monstruo grande.",
        "tags": ["heal", "comfort", "hard"],
        "priority": 6,
    },
    {
        "id": "reclamo",
        "name": "Dango Bird Call",
        "name_es": "Pío pío",
        "skill_es": "Dango reclamo",
        "effect": "Aumenta la probabilidad de que se te acerquen animaves (Spiribirds).",
        "tags": ["spiribird", "prep", "map"],
        "priority": 5,
    },
    {
        "id": "recolector",
        "name": "Dango Gatherer",
        "name_es": "Meloso",
        "skill_es": "Dango recolector",
        "effect": "Aumenta la cantidad de miel al recolectar.",
        "tags": ["farm", "gather"],
        "priority": 2,
    },
    {
        "id": "calculador",
        "name": "Dango Calculator",
        "name_es": "Kamura",
        "skill_es": "Dango calculador",
        "effect": "Aumenta los puntos Kamura al final de la misión.",
        "tags": ["farm", "rewards"],
        "priority": 5,
    },
    {
        "id": "revitalizador",
        "name": "Dango Reviver",
        "name_es": "Lunar",
        "skill_es": "Dango revitalizador",
        "effect": "Al desmayarte, restablece una vez la salud de aliados cercanos.",
        "tags": ["duo", "heal", "safety", "sns"],
        "priority": 7,
    },
    {
        "id": "cazador",
        "name": "Dango Escape Artist",
        "name_es": "Quemalenguas",
        "skill_es": "Dango cazador",
        "effect": "Reduce el gasto de resistencia al huir de monstruos grandes.",
        "tags": ["safety", "grab", "sns"],
        "priority": 4,
    },
    {
        "id": "bateador",
        "name": "Dango Temper",
        "name_es": "Vertiginoso",
        "skill_es": "Dango bateador",
        "effect": "Hace que aturdir a los monstruos sea más fácil.",
        "tags": ["attack", "parts", "farm", "sns"],
        "priority": 6,
    },
    {
        "id": "reconstituyente-stam",
        "name": "Invigorating Dango",
        "name_es": "De piña",
        "skill_es": "Dango glotón",
        "effect": "Reduce el consumo de resistencia tras comer. Ideal Dual Blades.",
        "tags": ["stamina", "db"],
        "priority": 7,
        "skip_dup": True,
    },
]

# Prefer unique catalog entries (skip intentional dup of gloton)
CATALOG = [d for d in DANGOS if not d.get("skip_dup")]

# Map food ES name → likely wiki / fextralife icon filenames
# We'll try Monster Hunter Wiki item icons and Kiranico CDN path patterns
ICON_CANDIDATES = {
    "asegurado": ["MHRise-Dango_Icon_Pink.png", "MHRS-Dango_Icon_Pink.png", "dango_strawberry.png"],
    "valor": ["MHRise-Dango_Icon_Purple.png", "MHRS-Dango_Icon_Purple.png"],
    "defensor-a": ["MHRise-Dango_Icon_Yellow.png", "MHRS-Dango_Icon_Yellow.png"],
    "medico-a": ["MHRise-Dango_Icon_Green.png", "MHRS-Dango_Icon_Green.png"],
    "refuerzo": ["MHRise-Dango_Icon_Blue.png", "MHRS-Dango_Icon_Blue.png"],
    "luchador": ["MHRise-Dango_Icon_Orange.png"],
    "debilitador": ["MHRise-Dango_Icon_Brown.png"],
    "adrenalina": ["MHRise-Dango_Icon_Red.png"],
    "pulidor": ["MHRise-Dango_Icon_White.png"],
    "gloton": ["MHRise-Dango_Icon_Yellow.png"],
    "currante": ["MHRise-Dango_Icon_Gold.png"],
    "lanzador": ["MHRise-Dango_Icon_Pink.png"],
    "piro": ["MHRise-Dango_Icon_Orange.png"],
    "inmunizador": ["MHRise-Dango_Icon_Brown.png"],
    "equilibrio": ["MHRise-Dango_Icon_Green.png"],
    "volante": ["MHRise-Dango_Icon_Cyan.png"],
    "conector": ["MHRise-Dango_Icon_Pink.png"],
    "superrecuper": ["MHRise-Dango_Icon_White.png"],
    "reclamo": ["MHRise-Dango_Icon_Green.png"],
    "recolector": ["MHRise-Dango_Icon_Yellow.png"],
    "calculador": ["MHRise-Dango_Icon_Blue.png"],
    "revitalizador": ["MHRise-Dango_Icon_Purple.png"],
    "cazador": ["MHRise-Dango_Icon_Red.png"],
    "bateador": ["MHRise-Dango_Icon_Orange.png"],
}


def try_download(url: str, dest: Path) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Huntboard/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
        if len(data) < 200 or b"not_found" in data[:80]:
            return False
        dest.write_bytes(data)
        return True
    except Exception:
        return False


def fetch_kiranico_page_icons() -> dict[str, str]:
    """Parse ES dangos page for avatar paths if present in HTML/JS."""
    url = "https://mhrise.kiranico.com/es/data/dangos"
    req = urllib.request.Request(url, headers={"User-Agent": "Huntboard/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    # Alpine may hydrate from inline JSON; search avatar paths
    avatars = re.findall(r'avatar"\s*:\s*"([^"]+)"', html)
    names = re.findall(r"first:sm:pl-6[^>]*>([^<]+)</td>", html)
    mapping = {}
    # Also try livewire / inertia payload
    m = re.search(r"window\.__dangos__\s*=\s*(\[.*?\]);", html, re.S)
    if m:
        try:
            arr = json.loads(m.group(1))
            for item in arr:
                if item.get("name") and item.get("avatar"):
                    mapping[item["name"]] = item["avatar"]
        except json.JSONDecodeError:
            pass
    print(f"page avatars found: {len(avatars)} names cells: {len(names)}")
    return mapping


def download_wiki_icons() -> dict[str, str]:
    """
    Try Monster Hunter Wiki Commons-style URLs for dango-colored item icons.
    Fallback: generate colored SVG dango placeholders labeled in Spanish.
    """
    # Known wiki paths for generic dango icons by color (MHRise item icons)
    base = "https://www.monsterhunterwiki.org/images"
    # We'll create local SVG icons styled like dango dumplings with color coding
    colors = {
        "asegurado": ("#e86a8a", "De fresa"),
        "valor": ("#7b4aa8", "Malicioso"),
        "defensor-a": ("#d4a24c", "Castaña+huevo"),
        "medico-a": ("#5aa86a", "Estimulante"),
        "refuerzo": ("#4aa8c8", "Mentolado"),
        "luchador": ("#e07020", "Reconstituyente"),
        "debilitador": ("#a67c52", "De patata"),
        "adrenalina": ("#c43b2a", "Magnamalo"),
        "pulidor": ("#d8d2c4", "Fiero"),
        "gloton": ("#e6c85c", "De piña"),
        "currante": ("#c9a227", "Cacahuete+"),
        "lanzador": ("#e86a8a", "Amorcito"),
        "piro": ("#ff6a2a", "Chispas"),
        "inmunizador": ("#6b4a3a", "De cacao"),
        "equilibrio": ("#6aaa5a", "Equilibrado"),
        "volante": ("#5ec8d8", "Chiclejoso"),
        "conector": ("#d86aa8", "Creavínculos"),
        "superrecuper": ("#f0ebe0", "Escondite"),
        "reclamo": ("#7ec86a", "Pío pío"),
        "recolector": ("#e8c84a", "Meloso"),
        "calculador": ("#4a8ad8", "Kamura"),
        "revitalizador": ("#9a6ad8", "Lunar"),
        "cazador": ("#d84a3a", "Quemalenguas"),
        "bateador": ("#e09040", "Vertiginoso"),
    }

    # Try downloading real icons from fextralife / wiki first for a few common ones
    # Pattern used by many MH wiki mirrors:
    remote_tries = [
        "https://static.wikia.nocookie.net/monsterhunter/images/{}/{}/MHRise-Dango_Icon_{}.png",
    ]

    local_map = {}
    for did, (color, label) in colors.items():
        dest = IMG_DIR / f"{did}.svg"
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <defs>
    <radialGradient id="g" cx="35%" cy="30%" r="70%">
      <stop offset="0%" stop-color="#fff6"/>
      <stop offset="55%" stop-color="{color}"/>
      <stop offset="100%" stop-color="#0006"/>
    </radialGradient>
  </defs>
  <rect width="128" height="128" rx="28" fill="#1a1410"/>
  <circle cx="64" cy="70" r="40" fill="url(#g)" stroke="#fff3" stroke-width="2"/>
  <circle cx="48" cy="52" r="10" fill="#fff4"/>
  <circle cx="64" cy="38" r="18" fill="{color}" stroke="#fff2" stroke-width="2"/>
  <circle cx="86" cy="48" r="14" fill="{color}" opacity=".9"/>
  <text x="64" y="118" text-anchor="middle" font-family="Segoe UI,sans-serif" font-size="10" fill="#f3e6d4">{label[:12]}</text>
</svg>'''
        dest.write_text(svg, encoding="utf-8")
        local_map[did] = f"/img/dangos/{did}.svg"

    # Attempt real PNG from monsterhunterwiki for dango-like consumable icons
    # Use Spiribird / well-known paths as last resort — better keep SVG if PNG fails.
    wiki_pngs = {
        # These are real MHRS item icon files on the wiki for dango-colored dumplings when available
        "pulidor": "https://cdn.kiranico.net/file/kiranico/mhrise-web/images/item/item_001.png",
    }
    for did, url in wiki_pngs.items():
        dest = IMG_DIR / f"{did}.png"
        if try_download(url, dest):
            local_map[did] = f"/img/dangos/{did}.png"
            print("downloaded", did, url)

    return local_map


def scrape_and_download_real_icons() -> dict[str, str]:
    """Pull dangos list HTML and resolve each food name to a Kiranico detail page icon if possible."""
    mapping = {}
    # Individual dango pages sometimes exist as /data/dangos/{id}
    # Probe CDN listing via known English slug → image
    # Example observed pattern on kiranico mhrise-web: /images/... 
    # We'll fetch English page and extract table rows with links
    url = "https://mhrise.kiranico.com/data/dangos"
    req = urllib.request.Request(url, headers={"User-Agent": "Huntboard/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    links = re.findall(r'href="(/data/dangos/\d+)"[^>]*>\s*([^<]+)\s*<', html)
    print(f"en dango links: {len(links)}")
    # Spanish names we care about
    wanted_es = {d["name_es"]: d["id"] for d in CATALOG}
    # Fetch ES page rows: name is first cell
    url_es = "https://mhrise.kiranico.com/es/data/dangos"
    req = urllib.request.Request(url_es, headers={"User-Agent": "Huntboard/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html_es = resp.read().decode("utf-8", errors="ignore")
    # rows like <td ...>Amorcito</td> ... href="/es/data/dangos/123"
    rows = re.findall(
        r"<td[^>]*>\s*([^<]+?)\s*</td>\s*<td[\s\S]*?href=\"(/es/data/dangos/\d+)\"",
        html_es,
    )
    print(f"es rows: {len(rows)}")
    for name, href in rows:
        name = name.strip()
        if name not in wanted_es:
            continue
        did = wanted_es[name]
        detail = "https://mhrise.kiranico.com" + href
        try:
            req2 = urllib.request.Request(detail, headers={"User-Agent": "Huntboard/1.0"})
            with urllib.request.urlopen(req2, timeout=20) as resp2:
                page = resp2.read().decode("utf-8", errors="ignore")
            imgs = re.findall(r'(https://cdn\.kiranico\.net/file/kiranico/mhrise-web[^\"\']+\.(?:png|jpg|webp))', page)
            imgs += re.findall(r'(/images/[^\"\']+\.(?:png|jpg|webp))', page)
            icon_url = None
            for im in imgs:
                if im.startswith("/"):
                    im = "https://cdn.kiranico.net/file/kiranico/mhrise-web" + im
                if "cover" in im:
                    continue
                icon_url = im
                break
            if not icon_url:
                continue
            ext = Path(icon_url).suffix or ".png"
            dest = IMG_DIR / f"{did}{ext}"
            if try_download(icon_url, dest):
                mapping[did] = f"/img/dangos/{did}{ext}"
                print("ok", name, "->", dest.name)
        except Exception as e:
            print("fail", name, e)
    return mapping


def main() -> None:
    fetch_kiranico_page_icons()
    icons = scrape_and_download_real_icons()
    if len(icons) < len(CATALOG) // 2:
        print("few real icons; filling SVG fallbacks")
        fallbacks = download_wiki_icons()
        for k, v in fallbacks.items():
            icons.setdefault(k, v)

    presets = [
        {
            "id": "duo-safe",
            "name": "Dúo seguro",
            "when": "Misiones difíciles / elders / primer intento",
            "slots": ["asegurado", "medico-a", "defensor-a"],
        },
        {
            "id": "farm-capture",
            "name": "Farm + captura",
            "when": "Investigaciones y farm de mats",
            "slots": ["debilitador", "currante", "lanzador"],
        },
        {
            "id": "db-dps",
            "name": "DB a full",
            "when": "Dual Blades elemental agresivo",
            "slots": ["luchador", "pulidor", "gloton"],
        },
        {
            "id": "sns-front",
            "name": "SnS de frente",
            "when": "Tankear aggro y openings",
            "slots": ["valor", "refuerzo", "bateador"],
        },
        {
            "id": "anomaly",
            "name": "Anomalía",
            "when": "A4+ / Qurio / combates largos",
            "slots": ["asegurado", "debilitador", "superrecuper"],
        },
    ]

    catalog = []
    for d in CATALOG:
        item = {
            "id": d["id"],
            "name": d["name"],
            "name_es": d["name_es"],
            "skill_es": d["skill_es"],
            "effect": d["effect"],
            "tags": d["tags"],
            "priority": d["priority"],
            "icon": icons.get(d["id"], f"/img/dangos/{d['id']}.svg"),
        }
        catalog.append(item)

    payload = {
        "note": "Nombres oficiales ES (comida + habilidad) vía Kiranico. Iconos locales.",
        "slots": 3,
        "catalog": catalog,
        "presets": presets,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {OUT_JSON} catalog={len(catalog)} icons={len(list(IMG_DIR.glob('*')))}")


if __name__ == "__main__":
    main()
