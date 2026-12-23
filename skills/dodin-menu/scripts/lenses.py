#!/usr/bin/env python3
"""Creative lenses for direction-finding, and a random pick among directions.

Ported from backend/agent/lenses.py and the selection step of
_exec_propose_directions in backend/agent/tools.py.

Usage:
  python lenses.py [--count 3] [--seed N]
      Print `count` lenses, each combining two different creative dimensions,
      with a starting point for the starter, the main and the dessert.

  python lenses.py --pick directions.json [--seed N]
      directions.json: [{"label": ..., "concept": ..., "lens": "..." | null,
                         "starters": ["first thought", "second", "third"],
                         "mains": [...], "desserts": [...]}, ...]
      Prints one direction chosen at random, preferring lens-driven ones, and a
      dish per course for every direction: never the first one that came to mind.
      The randomness is deliberate: it keeps the menu off the first idea.
"""
from __future__ import annotations

import argparse
import json
import random
import sys

TECHNIQUES = [
    "raw or acid-cooked",
    "fermented or pickled",
    "smoked",
    "steamed",
    "confit or slow-cooked in fat",
    "fried or tempura",
    "grilled over embers",
    "cold-set or jellied",
    "tartare or hand-chopped",
    "braised or slow-braised",
    "dried or dehydrated",
    "mousse, whipped, or aerated",
]

CULTURES = [
    # Spread over the world, so no single corner of it keeps coming up.
    "Japanese", "Korean", "Sichuan", "Cantonese", "Taiwanese", "Mongolian",
    "Vietnamese", "Thai", "Burmese", "Filipino", "Javanese", "Malaysian",
    "South Indian", "Bengali", "Punjabi", "Sri Lankan", "Afghan", "Nepali",
    "Persian", "Turkish", "Lebanese", "Georgian", "Yemeni", "Uzbek",
    "Moroccan", "Tunisian", "Egyptian", "Ethiopian", "Senegalese", "Nigerian", "Cape Malay",
    "Mexican", "Peruvian", "Brazilian", "Colombian", "Argentinian", "Jamaican", "Cajun and Creole",
    "Nordic", "Baltic", "Polish", "Hungarian", "Alpine", "British", "Flemish", "Surinamese",
    "Basque", "Portuguese", "Provençal", "Sicilian", "Tuscan", "Greek",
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


# Where the thinking starts. Kinds, never dishes: a dish named here would end up in a menu.
STARTER_BASES = [
    "a root or tuber", "a leaf or stalk", "a fruit, used savoury", "a pulse", "a grain, noodle or dough",
    "egg or dairy", "a nut or seed", "something from the sea, or cured",
]
MAIN_FORMS = [
    "one large piece, carved or opened at the table", "a pot or pan everyone ladles from",
    "several equal dishes, all at once", "parts that guests fill, wrap or dress themselves",
    "a composed plate for each guest", "a platter served lukewarm or cold", "something layered or set, cut in portions",
    "a broth or sauce with everything else around it", "small pieces, passed round and eaten by hand",
    "one part per guest, whole", "a bowl, built up in layers", "something cooked slowly in its own juices",
    "two contrasting halves, one hot and one cold", "a dressed centrepiece with sharp things beside it",
]
DESSERT_BASES = [
    "fresh or cooked fruit", "a grain or bread", "a nut or seed", "dairy", "egg", "chocolate, coffee or tea",
    "a spice, herb or flower", "a vegetable, used sweet",
]


def deal_starts(count: int = 3, rng: random.Random | None = None) -> list[str]:
    """A starting point per course for each lens, none dealt twice."""
    rng = rng or random.Random()
    hands = zip(*(rng.sample(deck, min(count, len(deck))) for deck in (STARTER_BASES, MAIN_FORMS, DESSERT_BASES)))
    return [f"starter from {s}; main as {m}; dessert from {d}" for s, m, d in hands]


def compose_lenses(count: int = 3, rng: random.Random | None = None) -> list[str]:
    rng = rng or random.Random()
    names = list(DIMENSIONS)
    pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]]
    # A deck, not a die: nothing is dealt twice, so the lenses don't all point the same way.
    decks = {name: rng.sample(values, len(values)) for name, values in DIMENSIONS.items()}
    lenses = []
    chosen = rng.sample(pairs, min(count, len(pairs)))
    while count <= 6 and sum("cultural_lens" in pair for pair in chosen) > 1:  # one kitchen at most, or it's a choice of trips
        chosen = rng.sample(pairs, min(count, len(pairs)))
    for a, b in chosen:
        part_a = _DIM_TEMPLATES[a].format(decks[a].pop())
        part_b = _DIM_TEMPLATES[b].format(decks[b].pop())
        lenses.append(f"{part_a} — {part_b[0].lower()}{part_b[1:]}")
    return lenses


def pick_direction(directions: list[dict], rng: random.Random | None = None) -> dict:
    rng = rng or random.Random()
    if not directions:
        raise ValueError("no directions to pick from")
    lens_driven = [d for d in directions if d.get("lens")]
    return rng.choice(lens_driven or directions)


COURSES = {"starters": "starter", "mains": "main", "desserts": "dessert"}


def pick_dish(dishes: list[str] | None, rng: random.Random | None = None) -> str | None:
    """A dish by chance, but never the first thought. A single one is the user's own wish and stays."""
    dishes = [d for d in dishes or [] if d.strip()]
    if len(dishes) < 2:
        return dishes[0] if dishes else None
    return (rng or random.Random()).choice(dishes[1:])


def pick_courses(direction: dict, rng: random.Random | None = None) -> dict:
    """The direction with one dish per course in place of the lists."""
    return ({k: v for k, v in direction.items() if k not in COURSES}
            | {one: pick_dish(direction.get(many), rng) for many, one in COURSES.items()})


def dishes_of(direction: dict) -> str:
    return "; ".join(f"{one}: {direction[one]}" for one in COURSES.values() if direction.get(one))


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
        data = [pick_courses(d, rng) for d in data]
        try:
            chosen = pick_direction(data, rng)
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 1
        print(json.dumps(chosen, ensure_ascii=False, indent=2))
        for d in data:
            if d is not chosen and dishes_of(d):
                print(f"Dishes for \"{d.get('label')}\": {dishes_of(d)}")
        print(f"\nSelected: \"{chosen.get('label')}\" — follow this direction; do not swap it.", file=sys.stderr)
        return 0

    for i, (lens, start) in enumerate(zip(compose_lenses(args.count, rng), deal_starts(args.count, rng)), 1):
        print(f"{i}. {lens}\n   Start: {start}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
