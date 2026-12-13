#!/usr/bin/env python3
"""Creative lenses for direction-finding, and a random pick among directions.

Ported from backend/agent/lenses.py and the selection step of
_exec_propose_directions in backend/agent/tools.py.

Usage:
  python lenses.py [--count 3] [--seed N]
      Print `count` lenses, each combining two different creative dimensions.

  python lenses.py --pick directions.json [--seed N]
      directions.json: [{"label": ..., "concept": ..., "lens": "..." | null}, ...]
      Prints one direction chosen at random, preferring lens-driven ones.
      The randomness is deliberate: it keeps the menu off the first idea.
"""
from __future__ import annotations

import argparse
import json
import random
import sys

TECHNIQUES = [
    "raw or acid-cooked (ceviche, crudo, aguachile)",
    "fermented or pickled",
    "smoked",
    "steamed",
    "confit or slow-cooked in fat",
    "fried or tempura",
    "grilled over embers",
    "cold-set or gel (aspic, panna cotta, gel)",
    "tartare or hand-chopped",
    "braised or slow-braised",
    "dried or dehydrated",
    "mousse, whipped, or aerated",
]

CULTURES = [
    "Japanese", "Korean", "Peruvian", "Moroccan", "Turkish", "Georgian",
    "Basque", "Nordic", "Thai", "Mexican", "Lebanese", "Sichuan",
    "Vietnamese", "Ethiopian", "Catalan", "Indian coastal", "Filipino",
    "Oaxacan", "Cantonese", "Provençal", "Alpine", "Greek", "Sicilian",
    "Tuscan", "Eastern European",
]

STRUCTURES = [
    "a single ingredient prepared three different ways",
    "vegetable as hero, protein as accent",
    "a condiment or sauce promoted to main event",
    "a classic comfort dish deconstructed",
    "a snack or street food elevated to a tasting-menu course",
    "a soup reimagined as a solid dish",
    "a warm salad or a cold main",
    "a grain, legume, or bread as the star",
]

TEXTURES = [
    "crispy or shattering",
    "silky or velvety smooth",
    "chewy or bouncy",
    "airy or ethereal",
    "crumbly",
    "gelatinous or wobbly",
    "crunchy-creamy contrast",
    "mousse-like or foamy",
]

FLAVOR_AXES = [
    "umami depth",
    "bitterness",
    "floral or aromatic notes",
    "spice heat",
    "nuttiness or toasted flavors",
    "mineral or brine",
    "sweet-savory tension",
    "sour or fermented funk",
    "herbal freshness",
    "smokiness",
]

DIMENSIONS: dict[str, list[str]] = {
    "technique": TECHNIQUES,
    "cultural_lens": CULTURES,
    "structure": STRUCTURES,
    "texture": TEXTURES,
    "flavor_axis": FLAVOR_AXES,
}

_DIM_TEMPLATES: dict[str, str] = {
    "technique": "Center on a {} preparation",
    "cultural_lens": "Borrow from {} culinary logic",
    "structure": "Frame the course as {}",
    "texture": "Target a {} texture",
    "flavor_axis": "Foreground {}",
}


def compose_lenses(count: int = 3, rng: random.Random | None = None) -> list[str]:
    rng = rng or random.Random()
    names = list(DIMENSIONS)
    pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]]
    lenses = []
    for a, b in rng.sample(pairs, min(count, len(pairs))):
        part_a = _DIM_TEMPLATES[a].format(rng.choice(DIMENSIONS[a]))
        part_b = _DIM_TEMPLATES[b].format(rng.choice(DIMENSIONS[b]))
        lenses.append(f"{part_a} — {part_b.lower()}")
    return lenses


def pick_direction(directions: list[dict], rng: random.Random | None = None) -> dict:
    rng = rng or random.Random()
    if not directions:
        raise ValueError("no directions to pick from")
    lens_driven = [d for d in directions if d.get("lens")]
    return rng.choice(lens_driven or directions)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--count", type=int, default=3)
    ap.add_argument("--pick", metavar="FILE", help="JSON list of directions to pick from")
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()
    rng = random.Random(args.seed)

    if args.pick:
        with open(args.pick, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            data = data.get("directions", [])
        try:
            chosen = pick_direction(data, rng)
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 1
        print(json.dumps(chosen, ensure_ascii=False, indent=2))
        print(f"\nSelected: \"{chosen.get('label')}\" — follow this direction; do not swap it.", file=sys.stderr)
        return 0

    for i, lens in enumerate(compose_lenses(args.count, rng), 1):
        print(f"{i}. {lens}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
