#!/usr/bin/env python3
"""Build clearly labeled design-only ZIPs for each title in games-data.js."""

import json
import re
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "games-data.js"
OUTPUT = ROOT / "mods" / "concepts"
ENTRY = re.compile(
    r'\{ slug: "([^"]+)", title: "([^"]+)", platforms: "([^"]+)", '
    r'type: "([^"]+)", cemu: (true|false)(?:, note: "([^"]*)")? \}'
)


def main():
    source = CATALOG.read_text(encoding="utf-8")
    games = [
        {
            "slug": match.group(1),
            "title": match.group(2),
            "platforms": match.group(3),
            "type": match.group(4),
            "cemu": match.group(5) == "true",
            "note": match.group(6),
        }
        for match in ENTRY.finditer(source)
    ]
    if not games:
        raise SystemExit("No Zelda game entries found in games-data.js")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    for game in games:
        slug = game["slug"]
        title = game["title"]
        platforms = game["platforms"]
        manifest = {
            "name": f"{title} — Steffel Mod Concept",
            "game": title,
            "platforms": platforms.split(", "),
            "author": "Steffel",
            "pack_type": "design concept",
            "status": "concept-only",
            "playable": False,
            "contains_game_files": False,
            "description": (
                "A planning brief for a possible original visual refresh and "
                "readability-focused polish. It contains no executable mod."
            ),
        }
        readme = f"""# {title}: Steffel Mod Concept

**Design concept only — this is not a playable mod.**

## Target

- Game: {title}
- Listed platforms: {platforms}
- Creator: Steffel

## Concept brief

Explore an original visual identity for **{title}** that fits the game's own
style and the practical limits of its listed platforms. Start with a small
color-and-material study, one original interface or artwork mockup, and a
readability pass. Treat these as proposals to develop—not finished assets or
claims about game compatibility.

## Prototype checklist

1. Choose one small, legally obtained asset or create a standalone mockup.
2. Make original replacement art without redistributing Nintendo assets or
   extracted game data.
3. Identify the exact game revision and platform before testing.
4. Test with the appropriate community mod tools and a game copy you own.
5. Document backups, install steps, known issues, and verified compatibility
   before calling any future build playable.

## What this ZIP contains

- This design brief.
- `manifest.json` with the target title and concept-only status.

It does **not** contain a game patch, executable, extracted files, or ready-to-
install replacement assets. There is no playable download for this title yet.
"""
        target = OUTPUT / f"{slug}-concept-pack.zip"
        with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("README.md", readme)
            archive.writestr("manifest.json", json.dumps(manifest, indent=2) + "\n")

    print(f"Built {len(games)} design-only concept packs in {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
