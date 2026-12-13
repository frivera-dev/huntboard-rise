#!/usr/bin/env python3
"""Build enriched Huntboard datasets from Rise/Sunbreak sources."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
IMG = ROOT / "static" / "img" / "monsters"

NAME_ES = {
    "Aknosom": "Aknosom",
    "Almudron": "Almudron",
    "Amatsu": "Amatsu",
    "Anjanath": "Anjanath",
    "Apex Arzuros": "Arzuros Apex",
    "Apex Diablos": "Diablos Apex",
    "Apex Mizutsune": "Mizutsune Apex",
    "Apex Rathalos": "Rathalos Apex",
    "Apex Rathian": "Rathian Apex",
    "Apex Zinogre": "Zinogre Apex",
    "Arzuros": "Arzuros",
    "Astalos": "Astalos",
    "Aurora Somnacanth": "Somnacanth Aurora",
    "Barioth": "Barioth",
    "Barroth": "Barroth",
    "Basarios": "Basarios",
    "Bazelgeuse": "Bazelgeuse",
    "Bishaten": "Bishaten",
    "Blood Orange Bishaten": "Bishaten Naranja Sanguínea",
    "Chameleos": "Chameleos",
    "Chaotic Gore Magala": "Gore Magala Caótico",
    "Crimson Glow Valstrax": "Valstrax Resplandor Carmesí",
    "Daimyo Hermitaur": "Daimyo Hermitaur",
    "Diablos": "Diablos",
    "Espinas": "Espinas",
    "Flaming Espinas": "Espinas Llameante",
    "Furious Rajang": "Rajang Furioso",
    "Gaismagorm": "Gaismagorm",
    "Garangolm": "Garangolm",
    "Gold Rathian": "Rathian Dorada",
    "Gore Magala": "Gore Magala",
    "Goss Harag": "Goss Harag",
    "Great Baggi": "Gran Baggi",
    "Great Izuchi": "Gran Izuchi",
    "Great Wroggi": "Gran Wroggi",
    "Jyuratodus": "Jyuratodus",
    "Khezu": "Khezu",
    "Kulu-Ya-Ku": "Kulu-Ya-Ku",
    "Kushala Daora": "Kushala Daora",
    "Lagombi": "Lagombi",
    "Lucent Nargacuga": "Nargacuga Lucente",
    "Lunagaron": "Lunagaron",
    "Magma Almudron": "Almudron de Magma",
    "Magnamalo": "Magnamalo",
    "Malzeno": "Malzeno",
    "Mizutsune": "Mizutsune",
    "Nargacuga": "Nargacuga",
    "Narwa The Allmother": "Narwa la Madre de Todo",
    "Primordial Malzeno": "Malzeno Primordial",
    "Pukei-Pukei": "Pukei-Pukei",
    "Pyre Rakna-Kadaki": "Rakna-Kadaki Pírea",
    "Rajang": "Rajang",
    "Rakna-Kadaki": "Rakna-Kadaki",
    "Rathalos": "Rathalos",
    "Rathian": "Rathian",
    "Risen Chameleos": "Chameleos Ascendido",
    "Risen Crimson Glow Valstrax": "Valstrax Resplandor Carmesí Ascendido",
    "Risen Kushala Daora": "Kushala Daora Ascendido",
    "Risen Shagaru Magala": "Shagaru Magala Ascendido",
    "Risen Teostra": "Teostra Ascendido",
    "Royal Ludroth": "Ludroth Real",
    "Scorned Magnamalo": "Magnamalo Desdeñado",
    "Seething Bazelgeuse": "Bazelgeuse Hirviente",
    "Seregios": "Seregios",
    "Shagaru Magala": "Shagaru Magala",
    "Shogun Ceanataur": "Shogun Ceanataur",
    "Silver Rathalos": "Rathalos Plateado",
    "Somnacanth": "Somnacanth",
    "Teostra": "Teostra",
    "Tetranadon": "Tetranadon",
    "Thunder Serpent Narwa": "Serpiente del Trueno Narwa",
    "Tigrex": "Tigrex",
    "Tobi-Kadachi": "Tobi-Kadachi",
    "Velkhana": "Velkhana",
    "Violet Mizutsune": "Mizutsune Violeta",
    "Volvidon": "Volvidon",
    "Wind Serpent Ibushi": "Serpiente del Viento Ibushi",
    "Zinogre": "Zinogre",
}

ELEMENT_ES = {
    "fire": "Fuego",
    "water": "Agua",
    "thunder": "Rayo",
    "ice": "Hielo",
    "dragon": "Dragón",
    "blast": "Explosión",
    "poison": "Veneno",
    "paralysis": "Parálisis",
    "sleep": "Sueño",
    "stun": "Aturdimiento",
    "exhaust": "Agotamiento",
    "fireblight": "Plaga de fuego",
    "waterblight": "Plaga de agua",
    "thunderblight": "Plaga de rayo",
    "iceblight": "Plaga de hielo",
    "blastblight": "Plaga explosiva",
    "hellfireblight": "Plaga infernal",
    "bloodblight": "Plaga de sangre",
    "defense down": "Defensa baja",
    "defensedown": "Defensa baja",
}

LOCALES = {
    "shrine-ruins": {
        "id": "shrine-ruins",
        "name": "Ruinas del Santuario",
        "name_en": "Shrine Ruins",
        "biome": "bosque templado",
        "camps": ["Campamento base", "Campamento alto zona 7", "Campamento zona 13"],
        "notes": "Spiribirds densos en zona 3-4. Buen mapa para farmear A4.",
        "hazards": ["Acantilados", "Viento"],
        "endemic": ["Spiribird verde", "Spiribird rojo", "Wirebug", "Poisontoad"],
    },
    "frost-islands": {
        "id": "frost-islands",
        "name": "Islas Heladas",
        "name_en": "Frost Islands",
        "biome": "hielo / costa",
        "camps": ["Campamento base", "Campamento zona 6", "Campamento zona 11"],
        "notes": "Lleva Antihielo. Muchos monstruos de hielo y Khezu.",
        "hazards": ["Hielo", "Caídas a agua gélida"],
        "endemic": ["Snowbeetle", "Brewhare", "Wirebug"],
    },
    "sandy-plains": {
        "id": "sandy-plains",
        "name": "Llanuras Arenosas",
        "name_en": "Sandy Plains",
        "biome": "desierto",
        "camps": ["Campamento base", "Campamento zona 8", "Campamento nocturno"],
        "notes": "Día/noche cambia spawns. Ideal Barroth / Diablos / Almudron.",
        "hazards": ["Calor", "Arena"],
        "endemic": ["Rhenoplos", "Delex", "Flashfly"],
    },
    "flooded-forest": {
        "id": "flooded-forest",
        "name": "Bosque Inundado",
        "name_en": "Flooded Forest",
        "biome": "pantano / jungla",
        "camps": ["Campamento base", "Campamento zona 6", "Campamento zona 11"],
        "notes": "Usa Ghillie Mantle para spiribirds. Mucha agua: ojo a mobility.",
        "hazards": ["Agua profunda", "Lodo"],
        "endemic": ["Gajau", "Spiribird", "Wirebug"],
    },
    "lava-caverns": {
        "id": "lava-caverns",
        "name": "Cavernas de Lava",
        "name_en": "Lava Caverns",
        "biome": "volcán / cuevas",
        "camps": ["Campamento base", "Campamento zona 8", "Campamento zona 14"],
        "notes": "Lleva Cool Drink. Muy usado en Anomalía y endgame.",
        "hazards": ["Lava", "Calor extremo"],
        "endemic": ["Uroktor", "Firebeetle", "Wirebug"],
    },
    "citadel": {
        "id": "citadel",
        "name": "Ciudadela",
        "name_en": "Citadel",
        "biome": "fortaleza / bosque nevado",
        "camps": ["Campamento base", "Campamento zona 7", "Campamento zona 13"],
        "notes": "Mapa Sunbreak clave: Lunagaron, Garangolm, Malzeno route.",
        "hazards": ["Nieve", "Murallas"],
        "endemic": ["Spiribird", "Wirebug", "Snowbeetle"],
    },
    "jungle": {
        "id": "jungle",
        "name": "Jungla",
        "name_en": "Jungle",
        "biome": "selva tropical",
        "camps": ["Campamento base", "Campamento zona 6", "Campamento zona 10"],
        "notes": "Espinas, Seregios, Nargacuga. Visibilidad baja: Flash Bomb útil.",
        "hazards": ["Vegetación densa", "Lluvia"],
        "endemic": ["Vespoid", "Hornetaur", "Wirebug"],
    },
    "coral-palace": {
        "id": "coral-palace",
        "name": "Palacio de Coral",
        "name_en": "Coral Palace",
        "biome": "arena especial",
        "camps": ["Entrada de misión"],
        "notes": "Arena de Narwa / Allmother. Prep completa antes de entrar.",
        "hazards": ["Rayo", "Plataformas"],
        "endemic": [],
    },
    "fortress": {
        "id": "fortress",
        "name": "Fortaleza Elgada",
        "name_en": "Elgado Outpost / Fortress",
        "biome": "fortaleza",
        "camps": ["Base Elgado"],
        "notes": "Hub Sunbreak: Anomalía, followers, melder, Qurious Crafting.",
        "hazards": [],
        "endemic": [],
    },
    "inferno": {
        "id": "inferno",
        "name": "Yermo Infernal",
        "name_en": "Yawning Abyss / Infernal Regions",
        "biome": "abismo",
        "camps": ["Entrada de misión"],
        "notes": "Gaismagorm y combates de historia finales.",
        "hazards": ["Qurio", "Caídas"],
        "endemic": [],
    },
}

# Locale membership for large monsters (Rise + Sunbreak)
MONSTER_LOCALES = {
    "Aknosom": ["shrine-ruins", "frost-islands"],
    "Almudron": ["shrine-ruins", "sandy-plains", "flooded-forest"],
    "Amatsu": ["citadel", "jungle"],
    "Anjanath": ["shrine-ruins", "sandy-plains", "flooded-forest", "citadel"],
    "Apex Arzuros": ["shrine-ruins", "flooded-forest"],
    "Apex Diablos": ["sandy-plains"],
    "Apex Mizutsune": ["flooded-forest", "shrine-ruins"],
    "Apex Rathalos": ["shrine-ruins", "lava-caverns"],
    "Apex Rathian": ["sandy-plains", "flooded-forest"],
    "Apex Zinogre": ["shrine-ruins", "frost-islands"],
    "Arzuros": ["shrine-ruins", "flooded-forest", "citadel"],
    "Astalos": ["shrine-ruins", "flooded-forest", "jungle"],
    "Aurora Somnacanth": ["frost-islands", "citadel"],
    "Barioth": ["frost-islands", "citadel"],
    "Barroth": ["sandy-plains"],
    "Basarios": ["lava-caverns", "sandy-plains"],
    "Bazelgeuse": ["shrine-ruins", "frost-islands", "sandy-plains", "flooded-forest", "lava-caverns"],
    "Bishaten": ["shrine-ruins", "flooded-forest"],
    "Blood Orange Bishaten": ["citadel", "frost-islands"],
    "Chameleos": ["shrine-ruins", "flooded-forest", "jungle"],
    "Chaotic Gore Magala": ["citadel", "jungle"],
    "Crimson Glow Valstrax": ["shrine-ruins", "frost-islands", "sandy-plains", "flooded-forest", "lava-caverns"],
    "Daimyo Hermitaur": ["flooded-forest", "sandy-plains", "jungle", "shrine-ruins"],
    "Diablos": ["sandy-plains"],
    "Espinas": ["jungle", "citadel"],
    "Flaming Espinas": ["lava-caverns", "citadel", "jungle"],
    "Furious Rajang": ["shrine-ruins", "frost-islands", "sandy-plains", "flooded-forest", "lava-caverns", "citadel", "jungle"],
    "Gaismagorm": ["inferno"],
    "Garangolm": ["flooded-forest", "citadel"],
    "Gold Rathian": ["shrine-ruins", "sandy-plains", "flooded-forest", "lava-caverns", "jungle"],
    "Gore Magala": ["citadel", "jungle"],
    "Goss Harag": ["frost-islands", "citadel"],
    "Great Baggi": ["frost-islands"],
    "Great Izuchi": ["shrine-ruins"],
    "Great Wroggi": ["lava-caverns"],
    "Jyuratodus": ["flooded-forest", "sandy-plains"],
    "Khezu": ["frost-islands", "lava-caverns"],
    "Kulu-Ya-Ku": ["sandy-plains", "shrine-ruins"],
    "Kushala Daora": ["frost-islands", "sandy-plains", "citadel"],
    "Lagombi": ["frost-islands"],
    "Lucent Nargacuga": ["shrine-ruins", "lava-caverns", "citadel", "jungle"],
    "Lunagaron": ["shrine-ruins", "frost-islands", "citadel", "jungle"],
    "Magma Almudron": ["lava-caverns"],
    "Magnamalo": ["shrine-ruins", "flooded-forest", "lava-caverns"],
    "Malzeno": ["shrine-ruins", "lava-caverns", "citadel"],
    "Mizutsune": ["shrine-ruins", "flooded-forest"],
    "Nargacuga": ["flooded-forest", "jungle", "shrine-ruins"],
    "Narwa The Allmother": ["coral-palace"],
    "Primordial Malzeno": ["citadel", "jungle", "shrine-ruins"],
    "Pukei-Pukei": ["sandy-plains", "shrine-ruins"],
    "Pyre Rakna-Kadaki": ["lava-caverns", "citadel"],
    "Rajang": ["shrine-ruins", "frost-islands", "sandy-plains", "flooded-forest", "lava-caverns", "citadel"],
    "Rakna-Kadaki": ["lava-caverns", "sandy-plains"],
    "Rathalos": ["shrine-ruins", "lava-caverns", "sandy-plains"],
    "Rathian": ["sandy-plains", "flooded-forest", "jungle"],
    "Risen Chameleos": ["flooded-forest", "jungle", "shrine-ruins"],
    "Risen Crimson Glow Valstrax": ["shrine-ruins", "lava-caverns", "citadel"],
    "Risen Kushala Daora": ["frost-islands", "citadel", "sandy-plains"],
    "Risen Shagaru Magala": ["citadel", "jungle"],
    "Risen Teostra": ["lava-caverns", "sandy-plains"],
    "Royal Ludroth": ["flooded-forest", "lava-caverns"],
    "Scorned Magnamalo": ["shrine-ruins", "lava-caverns", "citadel", "flooded-forest"],
    "Seething Bazelgeuse": ["lava-caverns", "citadel", "sandy-plains"],
    "Seregios": ["sandy-plains", "citadel", "jungle", "shrine-ruins"],
    "Shagaru Magala": ["citadel", "jungle"],
    "Shogun Ceanataur": ["flooded-forest", "jungle", "lava-caverns"],
    "Silver Rathalos": ["lava-caverns", "citadel", "shrine-ruins"],
    "Somnacanth": ["flooded-forest", "frost-islands"],
    "Teostra": ["lava-caverns", "sandy-plains"],
    "Tetranadon": ["shrine-ruins", "frost-islands", "flooded-forest"],
    "Thunder Serpent Narwa": ["coral-palace"],
    "Tigrex": ["sandy-plains", "frost-islands", "citadel"],
    "Tobi-Kadachi": ["shrine-ruins", "jungle"],
    "Velkhana": ["frost-islands", "citadel"],
    "Violet Mizutsune": ["flooded-forest", "citadel", "jungle"],
    "Volvidon": ["sandy-plains", "lava-caverns"],
    "Wind Serpent Ibushi": ["shrine-ruins"],
    "Zinogre": ["shrine-ruins", "frost-islands", "jungle"],
}

WEAK_PARTS = {
    "default": ["Cabeza", "Cola"],
    "Rathalos": ["Cabeza", "Alas", "Cola"],
    "Rathian": ["Cabeza", "Cola"],
    "Nargacuga": ["Cabeza", "Cola", "Alas"],
    "Magnamalo": ["Cabeza", "Brazo", "Cola"],
    "Malzeno": ["Cabeza", "Alas", "Cola"],
    "Lunagaron": ["Cabeza", "Patas delanteras", "Cola"],
    "Rajang": ["Cabeza", "Cola"],
    "Furious Rajang": ["Cabeza", "Brazos"],
    "Diablos": ["Cabeza", "Alas", "Cola"],
    "Tigrex": ["Cabeza", "Patas delanteras", "Cola"],
    "Zinogre": ["Cabeza", "Espalda", "Patas traseras"],
    "Crimson Glow Valstrax": ["Cabeza", "Pechera", "Alas", "Cola"],
    "Gaismagorm": ["Cabeza", "Brazos", "Cola"],
    "Espinas": ["Cabeza", "Espalda", "Cola"],
    "Gore Magala": ["Cabeza", "Antenas", "Alas", "Cola"],
    "Shagaru Magala": ["Cabeza", "Alas", "Cola"],
    "Primordial Malzeno": ["Cabeza", "Alas", "Cola"],
    "Amatsu": ["Cabeza", "Aletas", "Cola"],
    "Velkhana": ["Cabeza", "Alas", "Cola"],
    "Seregios": ["Cabeza", "Patas", "Cola"],
}

TRAP_RULES = {
    "elder": {"shock": False, "pitfall": False, "flash": True, "note": "Anciano: no se captura. Flash y Sonic según especie."},
    "default": {"shock": True, "pitfall": True, "flash": True, "note": "Shock + Pitfall OK. Flash si vuela."},
}

ELDERS = {
    "Chameleos", "Teostra", "Kushala Daora", "Wind Serpent Ibushi", "Thunder Serpent Narwa",
    "Narwa The Allmother", "Crimson Glow Valstrax", "Malzeno", "Gaismagorm", "Shagaru Magala",
    "Velkhana", "Amatsu", "Primordial Malzeno", "Risen Chameleos", "Risen Teostra",
    "Risen Kushala Daora", "Risen Crimson Glow Valstrax", "Risen Shagaru Magala",
}

# Extra endgame monsters missing from neryss dump
EXTRA = [
    {
        "name": "Chaotic Gore Magala",
        "species": "??? / elder-adjacent",
        "elements": [],
        "ailments": ["Frenzy", "Dragonblight"],
        "resistances": [{"element": "water"}, {"element": "ice"}],
        "weaknesses": [
            {"element": "fire", "stars": 3},
            {"element": "thunder", "stars": 2},
            {"element": "dragon", "stars": 1},
            {"element": "blast", "stars": 2},
        ],
    },
    {
        "name": "Shagaru Magala",
        "species": "elder dragon",
        "elements": [],
        "ailments": ["Frenzy"],
        "resistances": [{"element": "water"}, {"element": "ice"}],
        "weaknesses": [
            {"element": "dragon", "stars": 3},
            {"element": "fire", "stars": 2},
            {"element": "thunder", "stars": 1},
            {"element": "blast", "stars": 2},
            {"element": "poison", "stars": 2},
        ],
    },
    {
        "name": "Velkhana",
        "species": "elder dragon",
        "elements": ["ice"],
        "ailments": ["Iceblight"],
        "resistances": [{"element": "ice"}, {"element": "water"}],
        "weaknesses": [
            {"element": "fire", "stars": 3},
            {"element": "dragon", "stars": 2},
            {"element": "thunder", "stars": 1},
            {"element": "blast", "stars": 2},
        ],
    },
    {
        "name": "Amatsu",
        "species": "elder dragon",
        "elements": ["water"],
        "ailments": ["Waterblight", "Stun"],
        "resistances": [{"element": "water"}, {"element": "thunder"}],
        "weaknesses": [
            {"element": "dragon", "stars": 3},
            {"element": "fire", "stars": 2},
            {"element": "ice", "stars": 1},
            {"element": "blast", "stars": 2},
        ],
    },
    {
        "name": "Primordial Malzeno",
        "species": "elder dragon",
        "elements": ["dragon"],
        "ailments": ["Bloodblight", "Dragonblight"],
        "resistances": [{"element": "dragon"}, {"element": "water"}],
        "weaknesses": [
            {"element": "dragon", "stars": 2},
            {"element": "fire", "stars": 2},
            {"element": "thunder", "stars": 1},
            {"element": "blast", "stars": 2},
        ],
    },
    {
        "name": "Risen Kushala Daora",
        "species": "elder dragon",
        "elements": [],
        "ailments": ["Defense Down"],
        "resistances": [{"element": "water"}, {"element": "ice"}],
        "weaknesses": [
            {"element": "thunder", "stars": 3},
            {"element": "dragon", "stars": 2},
            {"element": "fire", "stars": 1},
            {"element": "blast", "stars": 2},
        ],
    },
    {
        "name": "Risen Teostra",
        "species": "elder dragon",
        "elements": ["fire"],
        "ailments": ["Fireblight", "Blastblight"],
        "resistances": [{"element": "fire"}, {"element": "dragon"}],
        "weaknesses": [
            {"element": "water", "stars": 3},
            {"element": "ice", "stars": 2},
            {"element": "thunder", "stars": 1},
            {"element": "blast", "stars": 1},
        ],
    },
    {
        "name": "Risen Crimson Glow Valstrax",
        "species": "elder dragon",
        "elements": ["dragon"],
        "ailments": ["Dragonblight"],
        "resistances": [{"element": "dragon"}],
        "weaknesses": [
            {"element": "ice", "stars": 3},
            {"element": "water", "stars": 2},
            {"element": "thunder", "stars": 1},
            {"element": "fire", "stars": 1},
            {"element": "blast", "stars": 2},
        ],
    },
    {
        "name": "Risen Shagaru Magala",
        "species": "elder dragon",
        "elements": [],
        "ailments": ["Frenzy"],
        "resistances": [{"element": "water"}, {"element": "ice"}],
        "weaknesses": [
            {"element": "dragon", "stars": 3},
            {"element": "fire", "stars": 2},
            {"element": "thunder", "stars": 2},
            {"element": "blast", "stars": 2},
        ],
    },
]

MR65_PRIORITY = {
    "Crimson Glow Valstrax": "urgent-next",
    "Furious Rajang": "recent",
    "Scorned Magnamalo": "goal-mr100",
    "Malzeno": "farm",
    "Lunagaron": "farm",
    "Garangolm": "farm",
    "Espinas": "farm",
    "Gore Magala": "farm",
    "Shagaru Magala": "farm",
    "Seething Bazelgeuse": "anomaly-farm",
    "Lucent Nargacuga": "anomaly-farm",
    "Silver Rathalos": "anomaly-farm",
    "Gold Rathian": "anomaly-farm",
    "Flaming Espinas": "anomaly-farm",
    "Violet Mizutsune": "anomaly-farm",
    "Chaotic Gore Magala": "late",
    "Primordial Malzeno": "late",
    "Amatsu": "late",
    "Velkhana": "late",
    "Risen Chameleos": "risen",
    "Risen Kushala Daora": "risen",
    "Risen Teostra": "risen",
    "Risen Crimson Glow Valstrax": "risen",
    "Risen Shagaru Magala": "risen",
    "Gaismagorm": "story",
    "Nargacuga": "a4",
    "Almudron": "a4",
    "Barioth": "a4",
    "Rakna-Kadaki": "a4",
    "Goss Harag": "a4",
    "Magnamalo": "a4",
    "Aurora Somnacanth": "a4",
    "Garangolm": "a4",
}


def slugify(name: str) -> str:
    s = name.lower().replace("'", "").replace(".", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def find_icon(name: str) -> str | None:
    variants = [
        name.replace(" ", "_"),
        name.replace(" ", "_").replace("-", "-"),
        name.replace("The ", "").replace(" ", "_"),
        name.replace("-", "_").replace(" ", "_"),
    ]
    # special cases
    specials = {
        "Narwa The Allmother": ["MHRise-Narwa_The_Allmother_Icon.png", "MHRise-Narwa_the_Allmother_Icon.png"],
        "Pyre Rakna-Kadaki": ["MHRS-Pyre_Rakna-Kadaki_Icon.png"],
        "Pyre Rakna-kadaki": ["MHRS-Pyre_Rakna-Kadaki_Icon.png"],
        "Teostra": ["MHRise-Teostra_icon.png", "MHRise-Teostra_Icon.png"],
        "Shagaru Magala": ["MHRS-Shagaru_Magala_Icon.png"],
    }
    candidates = []
    for v in variants:
        candidates += [
            f"MHRise-{v}_Icon.png",
            f"MHRS-{v}_Icon.png",
            f"MHRise-{v}_icon.png",
        ]
    candidates = specials.get(name, []) + candidates
    for c in candidates:
        if (IMG / c).exists():
            return f"/img/monsters/{c}"
    # fuzzy
    key = name.lower().replace(" ", "").replace("-", "").replace("'", "")
    for p in IMG.glob("*.png"):
        stem = p.stem.lower().replace("_", "").replace("-", "").replace("icon", "")
        if key in stem or stem.endswith(key) or key.replace("the", "") in stem:
            return f"/img/monsters/{p.name}"
    return None


def best_element(weaknesses: list[dict]) -> str | None:
    elems = ["fire", "water", "thunder", "ice", "dragon"]
    ranked = [w for w in weaknesses if w.get("element", "").lower() in elems]
    if not ranked:
        return None
    ranked.sort(key=lambda w: (-int(w.get("stars", 0)), w["element"]))
    return ranked[0]["element"].lower()


def hunt_tips(name: str, best: str | None, is_elder: bool) -> list[str]:
    tips = []
    if name == "Crimson Glow Valstrax":
        tips = [
            "Urgente de MR70: sube de 65→70 con investigaciones/anomalía y quests M6.",
            "Rompe pechera/alas para bajar agresividad del modo dragon.",
            "DB: lleva hielo o agua. SnS: raw Phecda o elemental hielo.",
            "Evita quedarte delante durante thrusters; usa Wirefall con timing.",
        ]
    elif name == "Furious Rajang":
        tips = [
            "Ya desbloqueado en vuestra ruta (tope MR70). Buen farm de materiales de poder.",
            "Debilidad clara a Hielo. No abuses del Shock Trap en modo enfurecido armado.",
            "SnS: Guard + Offensive Guard ayudan mucho. DB: mantén Demon Mode en flancos.",
        ]
    elif name == "Scorned Magnamalo":
        tips = [
            "Meta de MR100. Todavía no urgente, pero sirve como norte de progresión.",
            "Agua es tu mejor amigo. Rompe cola y brazos hellfire.",
        ]
    elif "Risen" in name:
        tips = [
            "Risen Elder: requiere alto Anomaly Research Level.",
            "Lleva max resists + Defiance / Embolden según arma.",
            "Prioridad: subir AR con investigaciones A4+ antes de forzar Risen.",
        ]
    else:
        tips = [
            f"Elemento recomendado: {ELEMENT_ES.get(best or '', best or 'raw')}.",
            "Rompe partes débiles primero para abrir ventanas de daño.",
            "En dúo: uno tankea aggro (SnS) y el otro castiga flancos (DB).",
        ]
    if is_elder:
        tips.append("No se captura. Lleva Flash Bombs y Max Potions de sobra.")
    else:
        tips.append("Captura acelera farm: Shock + Pitfall + Tranq x2.")
    return tips


def normalize_monster(raw: dict, idx: int) -> dict:
    name = raw["name"]
    # fix casing variants
    if name.lower() == "pyre rakna-kadaki":
        name = "Pyre Rakna-Kadaki"
    species = raw.get("species", "unknown")
    is_elder = name in ELDERS or "elder" in species.lower()
    weaknesses = raw.get("weaknesses", [])
    best = best_element(weaknesses)
    icon = find_icon(name)
    locales = MONSTER_LOCALES.get(name, [])
    traps = TRAP_RULES["elder"] if is_elder else TRAP_RULES["default"]
    threat = 10 if is_elder else 6
    if name in ("Great Izuchi", "Arzuros", "Great Baggi", "Great Wroggi", "Kulu-Ya-Ku", "Lagombi", "Aknosom", "Tetranadon"):
        threat = 2
    elif name in ("Volvidon", "Royal Ludroth", "Bishaten", "Pukei-Pukei", "Barroth", "Basarios", "Khezu"):
        threat = 3
    elif name in ("Tobi-Kadachi", "Rathian", "Somnacanth", "Jyuratodus", "Anjanath"):
        threat = 4
    elif name in ("Nargacuga", "Mizutsune", "Zinogre", "Rathalos", "Barioth"):
        threat = 5
    elif name in ("Magnamalo", "Almudron", "Diablos", "Tigrex", "Rakna-Kadaki", "Goss Harag", "Astalos", "Espinas", "Seregios", "Lunagaron", "Garangolm"):
        threat = 7
    elif name in ("Rajang", "Bazelgeuse", "Gore Magala", "Malzeno"):
        threat = 8
    elif name in ("Furious Rajang", "Seething Bazelgeuse", "Silver Rathalos", "Gold Rathian", "Lucent Nargacuga", "Flaming Espinas", "Violet Mizutsune", "Scorned Magnamalo"):
        threat = 9

    name_es = NAME_ES.get(name, name)
    aliases = sorted({name, name_es})
    return {
        "id": slugify(name),
        "name": name,
        "name_es": name_es,
        "aliases": aliases,
        "species": species,
        "threat": threat,
        "elements": [e.lower() for e in raw.get("elements", [])],
        "ailments": raw.get("ailments", []),
        "resistances": [{"element": r["element"].lower(), "label": ELEMENT_ES.get(r["element"].lower(), r["element"])} for r in raw.get("resistances", [])],
        "weaknesses": [
            {
                "element": w["element"].lower(),
                "stars": int(w.get("stars", 0)),
                "label": ELEMENT_ES.get(w["element"].lower(), w["element"]),
            }
            for w in weaknesses
        ],
        "best_element": best,
        "best_element_label": ELEMENT_ES.get(best or "", "Raw"),
        "weak_parts": WEAK_PARTS.get(name, WEAK_PARTS["default"]),
        "locales": locales,
        "icon": icon,
        "is_elder": is_elder,
        "traps": traps,
        "priority": MR65_PRIORITY.get(name, "roster"),
        "tips": hunt_tips(name, best, is_elder),
        "duo": {
            "sns": {
                "role": "Frente / guardias / Perfect Rush",
                "element": best or "raw",
                "notes": "Usa Guard Slash / Metsu para Offensive Guard. Abre headlocks.",
            },
            "db": {
                "role": "Flanco / Demon Mode / elemental DPS",
                "element": best or "raw",
                "notes": "Cambia a el arma elemental correcta. Spiral Slash + Shrouded Vault.",
            },
        },
        "anomaly": {
            "a4_relevant": name in {
                "Nargacuga", "Almudron", "Barioth", "Rakna-Kadaki", "Goss Harag",
                "Magnamalo", "Aurora Somnacanth", "Garangolm", "Anjanath", "Rathian",
            },
            "notes": "En RC65 ya tenéis A4. Subid Anomaly Research con investigations.",
        },
    }


def main() -> None:
    raw = json.loads((DATA / "rise_raw.json").read_text(encoding="utf-8"))
    by_name = {m["name"]: m for m in raw}
    for extra in EXTRA:
        by_name[extra["name"]] = extra
    # normalize Pyre key
    if "Pyre Rakna-kadaki" in by_name and "Pyre Rakna-Kadaki" not in by_name:
        by_name["Pyre Rakna-Kadaki"] = by_name.pop("Pyre Rakna-kadaki")
        by_name["Pyre Rakna-Kadaki"]["name"] = "Pyre Rakna-Kadaki"

    monsters = [normalize_monster(m, i) for i, m in enumerate(sorted(by_name.values(), key=lambda x: x["name"]))]
    missing_icons = [m["name"] for m in monsters if not m["icon"]]
    print(f"Monsters: {len(monsters)} | missing icons: {len(missing_icons)}")
    if missing_icons:
        print("  ", ", ".join(missing_icons[:20]))

    (DATA / "monsters.json").write_text(json.dumps(monsters, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "locales.json").write_text(json.dumps(list(LOCALES.values()), ensure_ascii=False, indent=2), encoding="utf-8")

    builds = {
        "players": [
            {
                "id": "p1",
                "name": "Cazador 1",
                "weapon": "sns",
                "weapon_label": "Espada y Escudo",
                "mr": 65,
                "color": "#e07020",
            },
            {
                "id": "p2",
                "name": "Cazador 2",
                "weapon": "db",
                "weapon_label": "Doble Daga",
                "mr": 65,
                "color": "#2ec4b6",
            },
        ],
        "sns": {
            "current_focus": "MR6 Climber → Urgent Valstrax → Anomaly gear",
            "progression": [
                {
                    "id": "sns-mr6-raw",
                    "tier": "Ahora (RC 65)",
                    "name": "Phecda Climber Raw",
                    "weapon": "Phecda's Asterism",
                    "element": "poison/raw",
                    "why": "Mejor escalador raw MR6+. Funciona en casi todo mientras subís a MR70/100.",
                    "armor": [
                        "Piezas MR6 accesibles (Rathalos / Teostra / Malzeno mix)",
                        "Prioriza Attack Boost, Weakness Exploit, Critical Boost",
                        "Guard 3+, Offensive Guard, Handicraft / Protective Polish",
                    ],
                    "skills": [
                        "Attack Boost 4-7",
                        "Weakness Exploit 3",
                        "Critical Boost 3",
                        "Critical Eye 4-7",
                        "Offensive Guard 3",
                        "Guard 3+",
                        "Handicraft / Protective Polish / Speed Sharpening",
                    ],
                    "switch_skills": ["Perfect Rush", "Metsu Shoryugeki", "Guard Slash", "Destroyer Oil"],
                    "farm": ["Investigaciones A4", "Malzeno / Lunagaron / Espinas", "Decoraciones Attack/Tenderizer"],
                },
                {
                    "id": "sns-bloodlust",
                    "tier": "MR6+ estable",
                    "name": "Chaotic Bloodlust SnS",
                    "weapon": "Lügen / Vérité (Gore Magala)",
                    "element": "dragon/raw",
                    "why": "Bloodlust + Coalescence dan afinidad fácil para dúos largos de anomalía.",
                    "armor": ["Gore Magala pieces", "Weakness Exploit talisman"],
                    "skills": ["Bloodlust", "Coalescence", "Attack Boost", "Handicraft", "Protective Polish", "Speed Sharpening"],
                    "switch_skills": ["Perfect Rush", "Shield Charge", "Metsu Shoryugeki"],
                    "farm": ["Gore Magala", "Chaotic Gore (más adelante)", "Afflicted mats A4"],
                },
                {
                    "id": "sns-elemental",
                    "tier": "Meta dúo elemental",
                    "name": "Elemental SnS Dual Pack",
                    "weapon": "Set por elemento (Fire/Water/Thunder/Ice/Dragon)",
                    "element": "matchup",
                    "why": "En dúo con DB elemental, sincronizar elemento destroza tiempos de caza.",
                    "armor": ["Element Attack 5", "Crit Element", "WEX", "Burst"],
                    "skills": ["Element Attack 5", "Critical Element", "Weakness Exploit 3", "Burst", "Offensive Guard"],
                    "switch_skills": ["Elemental Oil variants", "Perfect Rush"],
                    "farm": ["Armas elementales Risen / anomaly augment"],
                },
                {
                    "id": "sns-endgame",
                    "tier": "Objetivo lejano TU5",
                    "name": "Heaven-Sent Embolden Poison",
                    "weapon": "Phecda's Asterism",
                    "element": "poison",
                    "why": "Endgame raw/poison. Ideal cuando tengáis Amatsu / Risen gear.",
                    "armor": ["Risen Kaiser", "Tempest", "Risen Mizuha", "Virtue/Prudence", "Valstrax Epoch"],
                    "skills": ["Heaven-Sent", "Embolden", "Guard 5", "Offensive Guard 3", "Attack 7", "WEX 3", "Grinder (S)"],
                    "switch_skills": ["Guard Slash → Perfect Rush", "Metsu Shoryugeki"],
                    "farm": ["Amatsu", "Risen elders", "Qurious crafting"],
                },
            ],
        },
        "db": {
            "current_focus": "Elemental Dual Blades climber (prioridad #1 en Sunbreak)",
            "progression": [
                {
                    "id": "db-elem-climber",
                    "tier": "Ahora (RC 65)",
                    "name": "Elemental DB Climber",
                    "weapon": "1 arma por elemento (Magma / Mud / Discharge / Daora / Crimson Twinwing)",
                    "element": "matchup",
                    "why": "DB vive del elemental. Llevar las 5 armas cambia peores hunts en faciles.",
                    "armor": [
                        "Mix MR6 con Element Attack 5",
                        "Critical Eye + WEX + Crit Element",
                        "Constitution / Evade Extender / Stamina Surge",
                    ],
                    "skills": [
                        "Element Attack 5",
                        "Critical Element 2-3",
                        "Weakness Exploit 3",
                        "Critical Eye 5-7",
                        "Constitution 3+",
                        "Burst (si hay slot)",
                        "Speed Sharpening / Razor Sharp",
                    ],
                    "switch_skills": ["Spiral Slash", "Shrouded Vault", "Demon Flight", "Feral Demon Mode"],
                    "farm": ["A4 afflicted mats", "elemental weapon trees", "Hard Element jewels"],
                    "loadout_by_element": {
                        "fire": "Magma Shredders — Lunagaron, Chaotic Gore, Barioth",
                        "water": "Mud Shredders — Magnamalo, Teostra, Rathalos",
                        "thunder": "Double Discharge — Nargacuga, Mizutsune, Diablos",
                        "ice": "Daora's Ventus — Furious Rajang, Seething Bazel, Valstrax",
                        "dragon": "Crimson Twinwing / Silver Slicers — Malzeno, Gaismagorm, elders",
                    },
                },
                {
                    "id": "db-berserk",
                    "tier": "MR10+ confort",
                    "name": "Berserk Elemental DB",
                    "weapon": "Elemental set + Berserk play",
                    "element": "matchup",
                    "why": "Más agresivo en anomalía. Requiere Blood Rite / confort.",
                    "armor": ["Primordial / Risen mixes más adelante"],
                    "skills": ["Berserk", "Blood Rite", "Element Attack 5", "Constitution", "WEX"],
                    "switch_skills": ["Shrouded Vault", "Spiral Slash"],
                    "farm": ["Primordial Malzeno mats (post progreso)"],
                },
                {
                    "id": "db-heaven",
                    "tier": "Objetivo TU5",
                    "name": "Heaven-Sent Dragon Conversion Elemental",
                    "weapon": "Full elemental set",
                    "element": "matchup",
                    "why": "Heaven-Sent 3 = stamina/sharpness free en Demon Mode. Meta dúo.",
                    "armor": ["Tempest 3 + Valstrax Epoch 2"],
                    "skills": ["Heaven-Sent 3", "Dragon Conversion 2", "Element 5", "Latent Power", "Burst", "WEX"],
                    "switch_skills": ["Spiral Slash", "Shrouded Vault", "Demon Flight"],
                    "farm": ["Amatsu", "Risen Valstrax"],
                },
                {
                    "id": "db-blood",
                    "tier": "Anomalía late",
                    "name": "Blood Awakening Comfort DB",
                    "weapon": "Silver Slicers",
                    "element": "dragon",
                    "why": "Brilla vs Bloodblight en investigaciones largas.",
                    "armor": ["Primordial 3 + Risen Kushala 2"],
                    "skills": ["Blood Awakening 3", "Blood Rite 3", "Partbreaker 3", "Element Exploit", "Constitution"],
                    "switch_skills": ["Shrouded Vault", "Demon Flight"],
                    "farm": ["Primordial Malzeno", "Risen Kushala"],
                },
            ],
        },
        "shared_priority_skills": [
            {"name": "Weakness Exploit", "why": "Obligatorio en casi todas las builds."},
            {"name": "Critical Boost", "why": "Multiplica crits; SnS y DB lo aprovechan mucho."},
            {"name": "Attack Boost", "why": "Raw siempre útil; DB lo combina con elemental."},
            {"name": "Burst", "why": "Hits rápidos de SnS/DB activan Burst fácil."},
            {"name": "Wirebug Whisperer", "why": "Más Wirebugs = más Shrouded Vault / Metsu."},
            {"name": "Shockproof", "why": "Imprescindible en dúo para no cancelaros."},
            {"name": "Flinch Free", "why": "Mínimo 1 en multi."},
            {"name": "Earplugs / Windproof / Tremor", "why": "Comfort según monstruo."},
        ],
        "decorations_farm": [
            "Attack Jewel / Attack Jewel+",
            "Tenderizer Jewel (WEX)",
            "Critical Jewel",
            "Element Jewels / Hard Element",
            "Physique (Constitution)",
            "Guardian / Ironwall (SnS Guard)",
            "Chain Jewel (Burst)",
            "Shockproof Jewel",
        ],
    }
    (DATA / "builds.json").write_text(json.dumps(builds, ensure_ascii=False, indent=2), encoding="utf-8")

    progression = {
        "current_mr": 65,
        "current_cap": 70,
        "title": "Ruta RC 65 → Endgame Sunbreak",
        "milestones": [
            {
                "id": "mr70",
                "mr": 70,
                "title": "Subir a tope 70",
                "status": "active",
                "tasks": [
                    "Completar quests M★6 e investigaciones",
                    "Farmear Anomaly Investigations A4",
                    "Preparar set hielo/agua para Valstrax",
                ],
            },
            {
                "id": "valstrax",
                "mr": 70,
                "title": "Urgent: Star at World's End",
                "monster": "Crimson Glow Valstrax",
                "status": "next",
                "tasks": [
                    "Derrotar Crimson Glow Valstrax",
                    "Subir tope MR a 100",
                ],
            },
            {
                "id": "mr100",
                "mr": 100,
                "title": "Camino a MR100",
                "status": "locked",
                "tasks": [
                    "Spam anomaly + followers",
                    "Montar armas elementales DB completas",
                    "Augments Qurious en armas clave",
                ],
            },
            {
                "id": "scorned",
                "mr": 100,
                "title": "Urgent: Scorned Magnamalo",
                "monster": "Scorned Magnamalo",
                "status": "locked",
                "tasks": ["Derrotar Scorned Magnamalo", "Abrir MR al 999"],
            },
            {
                "id": "anomaly",
                "mr": 65,
                "title": "Anomaly Research",
                "status": "active",
                "tasks": [
                    "A1 MR10 · A2 MR20 · A3 MR30 · A4 MR50 (YA)",
                    "A5 en Anomaly Research Lv 81",
                    "A6 en Lv 111 · seguir subiendo a Risen",
                ],
            },
        ],
        "pre_hunt_checklist": [
            {"id": "ammo", "label": "Max Potion + Ancient Potion"},
            {"id": "heal", "label": "Mega Potion x10 / Dust of Life"},
            {"id": "buff", "label": "Demondrug / Armorskin (o Mega)"},
            {"id": "dash", "label": "Dash Juice (DB) / Adamant Seed"},
            {"id": "traps", "label": "Shock + Pitfall + Tranq (si no es elder)"},
            {"id": "flash", "label": "Flash Bomb x3"},
            {"id": "dung", "label": "Dung Bomb / Screamer según monstruo"},
            {"id": "element", "label": "Arma elemental correcta (sobre todo DB)"},
            {"id": "mantle", "label": "Revisar Switch Skills scrolls"},
            {"id": "shockproof", "label": "Shockproof / Flinch Free en dúo"},
        ],
        "duo_roles": {
            "sns": "Control de aggro, guardias, openings en cabeza, status oil.",
            "db": "DPS elemental continuo, parts break, castigo de flancos y mounts.",
        },
    }
    (DATA / "progression.json").write_text(json.dumps(progression, ensure_ascii=False, indent=2), encoding="utf-8")

    items = {
        "consumables": [
            {"id": "mega-potion", "name": "Mega Potion", "cat": "cura", "tip": "Cura base. Trae stack completo."},
            {"id": "max-potion", "name": "Max Potion", "cat": "cura", "tip": "Full HP + raise. Craft con Mega Nut + Dragon Toadstool."},
            {"id": "ancient", "name": "Ancient Potion", "cat": "cura", "tip": "Full HP/stamina max. Nunca salgas sin 1-2."},
            {"id": "dust", "name": "Dust of Life", "cat": "cura dúo", "tip": "Cura en área: clutch en dúo."},
            {"id": "lifepowder", "name": "Life Powder", "cat": "cura dúo", "tip": "Más barata que Dust; útil spam."},
            {"id": "demondrug", "name": "Demondrug / Mega Demondrug", "cat": "buff", "tip": "Attack hasta cart o muerte."},
            {"id": "armorskin", "name": "Armorskin / Mega Armorskin", "cat": "buff", "tip": "Defensa hasta cart."},
            {"id": "dash", "name": "Dash Juice", "cat": "stamina", "tip": "Obligatoria para DB Demon Mode."},
            {"id": "immunizer", "name": "Immunizer", "cat": "regen", "tip": "Sube recovery natural."},
            {"id": "might-seed", "name": "Might Seed / Pill", "cat": "buff corto", "tip": "Attack temporal pre-engage."},
            {"id": "adamant", "name": "Adamant Seed / Pill", "cat": "buff corto", "tip": "Defensa temporal."},
            {"id": "nullberry", "name": "Nulberry", "cat": "blight", "tip": "Limpia blights elementales."},
            {"id": "herbal", "name": "Herbal Medicine", "cat": "veneno", "tip": "Vs Espinas / Pukei / Lucent."},
            {"id": "energy", "name": "Energy Drink", "cat": "sueño", "tip": "Vs Somnacanth."},
        ],
        "tools": [
            {"id": "shock", "name": "Shock Trap", "tip": "Captura / openings. Menos efectivo en Rajang enfurecido."},
            {"id": "pitfall", "name": "Pitfall Trap", "tip": "Captura y combos largos."},
            {"id": "tranq", "name": "Tranq Bomb", "tip": "x2 tras trampa para captura."},
            {"id": "flash", "name": "Flash Bomb", "tip": "Derriba voladores. Algunos se adaptan."},
            {"id": "sonic", "name": "Sonic Bomb", "tip": "Diablos bajo tierra, etc."},
            {"id": "dung", "name": "Dung Bomb / Pod", "tip": "Separa invasores."},
            {"id": "barrel", "name": "Large Barrel Bomb", "tip": "Sleep bomb / knockdown."},
            {"id": "wyvern", "name": "Wyvernblast / pods", "tip": "Según build; pods de aturdimiento ayudan a SnS."},
        ],
        "camp_route": [
            "Spiribirds: verde (HP) > rojo (atk) > naranja (def) > amarillo (stamina)",
            "Wirebugs extras en mapa antes del engage",
            "Great Wirebug shortcuts memorizados por locale",
            "En dúo: split spiribirds 30s y reunir en icono del monstruo",
        ],
    }
    (DATA / "items.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    meta = {
        "app": "Huntboard Rise",
        "subtitle": "Companion dúo · Sunbreak RC65",
        "game": "Monster Hunter Rise: Sunbreak",
        "players": builds["players"],
        "elements": [
            {"id": "fire", "label": "Fuego", "color": "#ff5a36"},
            {"id": "water", "label": "Agua", "color": "#3aa7ff"},
            {"id": "thunder", "label": "Rayo", "color": "#ffd23f"},
            {"id": "ice", "label": "Hielo", "color": "#7fe7ff"},
            {"id": "dragon", "label": "Dragón", "color": "#c45cff"},
            {"id": "blast", "label": "Explosión", "color": "#ff9f1c"},
            {"id": "poison", "label": "Veneno", "color": "#9bbb3c"},
            {"id": "paralysis", "label": "Parálisis", "color": "#f4d35e"},
            {"id": "sleep", "label": "Sueño", "color": "#90dbf4"},
        ],
        "nav": [
            {"id": "ready", "label": "A cazar"},
            {"id": "atlas", "label": "Atlas"},
            {"id": "builds", "label": "Builds"},
            {"id": "zones", "label": "Zonas"},
            {"id": "ruta", "label": "Ruta"},
        ],
    }
    (DATA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Data build OK")


if __name__ == "__main__":
    main()
