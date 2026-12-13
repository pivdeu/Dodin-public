# Ideation: directions and inspiration

Distilled from `prompts/plan_discovery.py`, `propose_directions.py`,
`select_recipes.py` and `agent/lenses.py`.

## Reading the brief

- **Recipes the user brings** are on the menu, adapted as needed, even when
  they clash with a constraint (a Beef Wellington for a pescatarian table
  becomes a salmon en croûte). Links "for inspiration" are context, not courses.
- **Course count**: what the user asked for. Add a course only if the meal
  would be obviously incomplete (all savoury, nobody said "no dessert").
  Don't default to five; 3–5 is typical for a tasting menu.
- **What's missing**: across what you have, check the five pillars (acid,
  fat, bitter, sweet, umami; watch bitterness in rich menus), volume and
  weight, textures, techniques, cuisine coherence. Gaps are specific: "a cold,
  acidic opener against the rich main", not "something light".

## Directions

Offer two or three directions that are **genuinely different territories**,
not three versions of one idea. Each: a short label, the idea and arc in a
sentence or two, the courses in outline, and why it fits this occasion,
season and region.

- When a direction centres on a technique, the technique should reveal the
  ingredient at its best, not show off.
- When it departs from a classical pairing, know the structure it keeps.
- Ingredient and moment: what is at peak in the user's region now; what the
  weather and occasion want.
- The region decides what's in the shops, not which cuisine to cook. The
  user's dishes set the lineage.

**If the directions feel safe**, deal yourself constraints:
`python scripts/lenses.py` prints three random lenses (a technique, a
culture, a structure, a texture or a flavour axis, combined in pairs), e.g.
"Center on a smoked preparation — borrow from Georgian culinary logic". Let
one or two reshape a direction. If a lens contradicts what the user asked,
take its spirit or drop it; the user wins. (`lenses.py --pick FILE` picks
one direction at random, preferring lens-driven ones, if you want the dice
to choose for you.)

## Searching for inspiration

Use the host's web search; fetch a page when you need the actual recipe.

**Make queries a food editor would type**: concrete ingredient, technique,
cuisine, chef or pairing. Never vibe-words ("surprising", "unexpected",
"unusual", "creative", "unique", "elevated"): they find pages that *call
themselves* surprising.

Patterns that find non-obvious results:
- chef: "beetroot Redzepi recipe", "celeriac Passard"
- another cuisine's logic: "Japanese artichoke tasting menu"
- technique-first: "koji-cured carrot", "hay-smoked duck"
- fine dining: "[ingredient] Michelin recipe"
- unexpected role: "parsnip white chocolate dessert"
- pairing: "endive miso broth", "cauliflower coffee"

**Language**: search a cuisine in its own language (French dessert → French).

**Sources**: prefer serious sites (Serious Eats, NYT Cooking, Bon Appétit,
Food52, Epicurious, chefs' own sites, the cuisine's own respected sites)
and single-recipe pages over roundups.

A few searches are usually enough (2–4). Stop when you have what you need.

**Attribution is real or absent.** Name a source only if you found it in a
search result or opened it. If the idea is your own, say nothing about a
source. When a page is paywalled or won't load, use what the search result
showed, or `python scripts/fetch_recipe.py URL --out menus/<slug>/sources/`
(reads the recipe data many sites embed), or move on.

## Presenting

Short. The directions, then one question: which one, or what to change.
If you asked questions about the occasion, ask them in the same message,
not before.
