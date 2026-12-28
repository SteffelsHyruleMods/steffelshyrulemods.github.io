#!/usr/bin/env python3
"""Generate original Zelda catalog covers and BOTW randomizer profile packs."""

import hashlib
import html
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "games-data.js"
COVERS = ROOT / "assets" / "mod-covers"
BOTW_PACKS = ROOT / "mods" / "breath-of-the-wild"
ENTRY = re.compile(
    r'\{ slug: "([^"]+)", title: "([^"]+)", platforms: "([^"]+)", '
    r'type: "([^"]+)", cemu: (true|false)(?:, note: "([^"]*)")? \}'
)

ENEMIES = {
    "bokoblin_scout": "Enemy_Bokoblin_Junior",
    "bokoblin_veteran": "Enemy_Bokoblin_Middle",
    "lizalfos_scout": "Enemy_Lizalfos_Junior",
    "lizalfos_veteran": "Enemy_Lizalfos_Middle",
    "moblin_scout": "Enemy_Moriblin_Junior",
    "moblin_veteran": "Enemy_Moriblin_Middle",
}

PROFILE_PACKS = [
    {
        "slug": "dawn-patrol",
        "name": "Dawn Patrol",
        "description": "A gentler camp shuffle weighted toward junior Bokoblins, Lizalfos, and Moblins.",
        "weights": {
            "bokoblin_scout": 50.0,
            "lizalfos_scout": 30.0,
            "moblin_scout": 20.0,
        },
    },
    {
        "slug": "hyrule-road-mix",
        "name": "Hyrule Road Mix",
        "description": "A balanced mix of junior and middle-tier Bokoblin, Lizalfos, and Moblin camp enemies.",
        "weights": {
            "bokoblin_scout": 20.0,
            "bokoblin_veteran": 10.0,
            "lizalfos_scout": 20.0,
            "lizalfos_veteran": 10.0,
            "moblin_scout": 20.0,
            "moblin_veteran": 20.0,
        },
    },
    {
        "slug": "nightfall-challenge",
        "name": "Nightfall Challenge",
        "description": "A tougher camp shuffle favoring middle-tier enemies while retaining some junior variants.",
        "weights": {
            "bokoblin_veteran": 30.0,
            "lizalfos_scout": 10.0,
            "lizalfos_veteran": 30.0,
            "moblin_scout": 10.0,
            "moblin_veteran": 20.0,
        },
    },
    {
        "slug": "bokoblin-brigade",
        "name": "Bokoblin Brigade",
        "description": "A Bokoblin-only camp shuffle with a mix of junior and middle-tier variants.",
        "weights": {
            "bokoblin_scout": 60.0,
            "bokoblin_veteran": 40.0,
        },
    },
    {
        "slug": "lizalfos-ambush",
        "name": "Lizalfos Ambush",
        "description": "An all-Lizalfos camp shuffle, weighted toward junior variants.",
        "weights": {
            "lizalfos_scout": 70.0,
            "lizalfos_veteran": 30.0,
        },
    },
    {
        "slug": "moblin-strongholds",
        "name": "Moblin Strongholds",
        "description": "A Moblin-only camp shuffle with more junior than middle-tier variants.",
        "weights": {
            "moblin_scout": 60.0,
            "moblin_veteran": 40.0,
        },
    },
    {
        "slug": "balanced-wilds",
        "name": "Balanced Wilds",
        "description": "An even mix of all six included Bokoblin, Lizalfos, and Moblin variants.",
        "weights": {
            "bokoblin_scout": 17.0,
            "bokoblin_veteran": 17.0,
            "lizalfos_scout": 16.0,
            "lizalfos_veteran": 16.0,
            "moblin_scout": 17.0,
            "moblin_veteran": 17.0,
        },
    },
    {
        "slug": "scouts-trial",
        "name": "Scout's Trial",
        "description": "A junior-enemy-only camp shuffle across Bokoblins, Lizalfos, and Moblins.",
        "weights": {
            "bokoblin_scout": 34.0,
            "lizalfos_scout": 33.0,
            "moblin_scout": 33.0,
        },
    },
    {
        "slug": "veterans-gauntlet",
        "name": "Veteran's Gauntlet",
        "description": "A middle-tier-only camp shuffle across Bokoblins, Lizalfos, and Moblins.",
        "weights": {
            "bokoblin_veteran": 34.0,
            "lizalfos_veteran": 33.0,
            "moblin_veteran": 33.0,
        },
    },
]

OOT_PROFILE_PACKS = [
    {
        "slug": "classic-forest",
        "name": "Classic Forest",
        "description": "Keep the Kokiri Forest entrance gated by normal progression requirements.",
        "settings_string": "B42JKRANFJBAAKAJAA",
    },
    {
        "slug": "open-hyrule",
        "name": "Open Hyrule",
        "description": "Start with the forest, Kakariko gate, and Door of Time open.",
        "settings_string": "R42JKRANFJBAAKAJAA",
    },
    {
        "slug": "door-of-time-open",
        "name": "Door of Time Open",
        "description": "Begin with the Door of Time already open.",
        "settings_string": "M42JKRANFJBAAKAJAA",
    },
    {
        "slug": "gerudo-sprint",
        "name": "Gerudo Sprint",
        "description": "Use the faster Gerudo Fortress route: rescue one carpenter for the card.",
        "settings_string": "V42JKRANFJBAAKAJAA",
    },
    {
        "slug": "gerudo-freedom",
        "name": "Gerudo Freedom",
        "description": "Start with the Gerudo Card and fortress access already unlocked.",
        "settings_string": "D52JKRANFJBAAKAJAA",
    },
    {
        "slug": "bridge-shortcut",
        "name": "Bridge Shortcut",
        "description": "Use an always-open Rainbow Bridge and require no Ganon's Tower trials.",
        "settings_string": "D8AJKRANFJBAAKAJAA",
    },
    {
        "slug": "dungeon-keysanity",
        "name": "Dungeon Key Hunt",
        "description": "Shuffle dungeon maps, compasses, small keys, and boss keys into the general pool.",
        "settings_string": "D42JKRAYGJBAAKAJAA",
    },
    {
        "slug": "master-quest",
        "name": "Master Quest Journey",
        "description": "Use the Master Quest dungeon layout set.",
        "settings_string": "D42JKRANFLBAAKAJAA",
    },
    {
        "slug": "skulltula-expedition",
        "name": "Skulltula Expedition",
        "description": "Shuffle all Gold Skulltula token rewards into the item pool.",
        "settings_string": "D42JKRANFKBAAKAJAA",
    },
    {
        "slug": "hard-hero",
        "name": "Hard Hero Challenge",
        "description": "Use hard difficulty and ensure each dungeon has one major item.",
        "settings_string": "D43JKRANFJBAAKAJAJ",
    },
]


def make_cover(slug, title, label):
    digest = hashlib.sha256(slug.encode("utf-8")).digest()
    hue = int.from_bytes(digest[:2], "big") % 360
    details = []
    for index in range(7):
        x = 70 + digest[index] % 500
        y = 35 + digest[index + 7] % 210
        radius = 18 + digest[index + 14] % 58
        details.append(
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="none" '
            f'stroke="hsl({hue}, 28%, 48%)" stroke-opacity=".22"/>'
        )
    safe_title = html.escape(title)
    safe_label = html.escape(label)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" role="img" aria-labelledby="title desc">
  <title id="title">{safe_title} — {safe_label}</title>
  <desc id="desc">Original abstract slate-and-gold illustration for {safe_title}; not an in-game screenshot.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="hsl({hue}, 30%, 18%)"/>
      <stop offset="1" stop-color="#09110d"/>
    </linearGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
      <stop stop-color="#efcf82"/>
      <stop offset="1" stop-color="#b88735"/>
    </linearGradient>
  </defs>
  <rect width="640" height="360" fill="url(#bg)"/>
  <g>{''.join(details)}</g>
  <path d="M320 38 430 99v132L320 322 210 231V99z" fill="#09110d" fill-opacity=".72" stroke="url(#gold)" stroke-width="3"/>
  <path d="M320 70 398 116v96l-78 65-78-65v-96z" fill="none" stroke="#719a7c" stroke-opacity=".7" stroke-width="2"/>
  <path d="m320 102 56 113h-36l-20-45-20 45h-36z" fill="url(#gold)" fill-opacity=".9"/>
  <text x="320" y="286" text-anchor="middle" fill="#f4f0e7" font-family="Georgia,serif" font-size="24" font-weight="bold">{safe_title}</text>
  <text x="320" y="333" text-anchor="middle" fill="#efcf82" font-family="Arial,sans-serif" font-size="13" letter-spacing="3">{safe_label.upper()}</text>
</svg>
"""


def read_games():
    source = CATALOG.read_text(encoding="utf-8")
    games = [
        {
            "slug": match.group(1),
            "title": match.group(2),
            "platforms": match.group(3),
        }
        for match in ENTRY.finditer(source)
    ]
    if not games:
        raise SystemExit("No Zelda game entries found in games-data.js")
    return games


def build_catalog_covers(games):
    COVERS.mkdir(parents=True, exist_ok=True)
    for game in games:
        cover = make_cover(game["slug"], game["title"], "Zelda game page illustration")
        (COVERS / f'{game["slug"]}.svg').write_text(cover, encoding="utf-8")


def build_profile_packs():
    for pack in PROFILE_PACKS:
        weights = pack["weights"]
        if abs(sum(weights.values()) - 100.0) > 0.000001:
            raise ValueError(f'{pack["name"]} weights must total 100')

        slug = pack["slug"]
        name = pack["name"]
        profile = {
            "name": name,
            "description": pack["description"],
            "author": "Steffel",
            "items": [
                "Randomizes overworld enemy camps in Breath of the Wild",
                "Uses Bokoblin, Lizalfos, and Moblin variants",
                "Requires the randomizer's DLC/AOC enemy-camp data",
            ],
            "lists": {
                "steffelEnemyShuffle": {
                    ENEMIES[enemy]: weight for enemy, weight in weights.items()
                }
            },
            "patches": {
                "#enemycamps": {
                    "UnitConfigName": "@steffelEnemyShuffle"
                }
            },
        }
        cover = make_cover(slug, name, "BOTW Cemu randomizer profile")
        manifest = {
            "name": name,
            "game": "The Legend of Zelda: Breath of the Wild (Wii U)",
            "platform": "Cemu",
            "category": "Randomizer profile",
            "author": "Steffel",
            "version": "1.0.0",
            "status": "profile pack; requires the separate randomizer app",
            "playable": False,
            "profile_file": "profile.json",
            "requires": [
                "A legally obtained Breath of the Wild Wii U game dump",
                "Cemu",
                "RoccoDev's Breath of the Wild Randomizer application",
                "The randomizer's DLC/AOC enemy-camp data",
            ],
        }
        readme = f"""# {name}

{pack["description"]}

## What this download is

This is a custom profile for the community Breath of the Wild Randomizer. It is not a standalone application or a finished game patch.

## Requirements

- Your own legally obtained Wii U copy of Breath of the Wild and Cemu.
- RoccoDev's [Breath of the Wild Randomizer](https://github.com/roccodev/botw-randomizer). It is source code and must be built; see the project's README and include its Git submodules when building.
- The randomizer's DLC/AOC enemy-camp data.

## Setup

1. Extract this ZIP.
2. Copy `profile.json` into the randomizer's `RandomizerProfiles` folder.
3. Build and launch the separate randomizer app, choose **{name}**, and generate output using your own game files.
4. Follow the randomizer's instructions to load its generated files in Cemu. Back up your game files first.

The `cover.svg` file is original promotional artwork, not a screenshot from the game.
"""
        target_dir = BOTW_PACKS / slug
        target_dir.mkdir(parents=True, exist_ok=True)
        (COVERS / f"{slug}.svg").write_text(cover, encoding="utf-8")
        target = target_dir / f"{slug}.zip"
        with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("README.md", readme)
            archive.writestr("manifest.json", json.dumps(manifest, indent=2) + "\n")
            archive.writestr("profile.json", json.dumps(profile, indent=2) + "\n")
            archive.writestr("cover.svg", cover)


def build_oot_profile_packs():
    target_root = ROOT / "mods" / "ocarina-of-time"
    for pack in OOT_PROFILE_PACKS:
        slug = pack["slug"]
        name = pack["name"]
        cover = make_cover(slug, name, "OOT N64 randomizer preset")
        manifest = {
            "name": name,
            "game": "The Legend of Zelda: Ocarina of Time (Nintendo 64)",
            "platform": "Nintendo 64 / compatible emulator",
            "category": "Randomizer settings preset",
            "author": "Steffel",
            "version": "1.0.0",
            "randomizer_version": "2.23.6 f.LUM",
            "status": "settings preset; requires the separate randomizer and a legal ROM",
            "playable": False,
            "profile_file": "settings.txt",
            "requires": [
                "A legally obtained Ocarina of Time NTSC-U 1.0 ROM",
                "AmazingAmpharos OoT Randomizer version 2.23.6 f.LUM or compatible",
            ],
        }
        readme = f"""# {name}

{pack["description"]}

## What this download is

This ZIP contains a settings-string preset for the Ocarina of Time Randomizer. It is not a game ROM, a finished patched game, or a standalone randomizer application. The string targets the randomizer settings format from version 2.23.6 f.LUM.

## Requirements

- Your own legally obtained Ocarina of Time NTSC-U 1.0 ROM.
- The [AmazingAmpharos OoT Randomizer](https://github.com/AmazingAmpharos/OoT-Randomizer/releases), version 2.23.6 f.LUM or a compatible version.
- A Nintendo 64 console or compatible emulator for playing the generated output.

## Setup

1. Extract this ZIP and open `settings.txt`.
2. Launch the randomizer and use its **Import Settings String** control to paste the string.
3. Select your own ROM and generate a seed. Keep the randomizer's normal logic checks enabled.
4. Follow the randomizer's instructions to play the output. Back up your files first.

No game data or randomizer source is included. `cover.svg` is original promotional artwork, not a gameplay screenshot.
"""
        target_dir = target_root / slug
        target_dir.mkdir(parents=True, exist_ok=True)
        (COVERS / f"{slug}.svg").write_text(cover, encoding="utf-8")
        target = target_dir / f"{slug}.zip"
        with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("README.md", readme)
            archive.writestr("manifest.json", json.dumps(manifest, indent=2) + "\n")
            archive.writestr("settings.txt", pack["settings_string"] + "\n")
            archive.writestr("cover.svg", cover)


def main():
    games = read_games()
    build_catalog_covers(games)
    build_profile_packs()
    build_oot_profile_packs()
    print(
        f"Built {len(games)} original game illustrations and "
        f"{len(PROFILE_PACKS)} additional BOTW and "
        f"{len(OOT_PROFILE_PACKS)} OOT randomizer preset packs."
    )


if __name__ == "__main__":
    main()
