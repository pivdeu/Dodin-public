# Composing the menu

The composing itself (idea, dishes, arc, critique, name) is in `SKILL.md`, and
comes first. This file turns that design into recipes worth cooking. If the
design has no idea sentence or no name yet, go back and finish it.

Inputs: the fetched sources (`sources/*.json`), guest count, user notes and
constraints, the approved draft and selected directions, locale (language,
measurement system, region, month, hemisphere).

## Locale rules

- Write everything in the user's language, in their measurement system
  (g/kg/ml/L/°C for metric; oz/lb/cups/tsp/tbsp/°F for imperial). Sources may
  be in any language.
- **Availability** (see *Place and season* in `SKILL.md`):
  for an ingredient that is hard to find where the user lives, say where to get it;
  substitute it if it is rare or very expensive there. The question is not "does it taste similar?"
  but "does it perform the same structural role?" When substituting an acid,
  use the one native to the dish's lineage. Mention the substitution naturally
  in the instructions (what stands in for what).
  Don't substitute what is available everywhere.
- **Season**: if a key ingredient can't be had now, or is poor now, substitute
  something with the same structural role. Imported is no reason to drop it; something else
  tasting better in that role is. Don't mention the season or month in titles, descriptions or the
  signature move.

## Step 1 — Analyse each recipe (internally)

Pillars (acid, fat, bitter, sweet, umami — watch bitterness), volume and
weight, textures, techniques, cuisine and its cultural associations.

## Step 2 — The idea (signature move)

The idea sentence from the design. Hold every recipe against it: what in this
dish carries the idea? If nothing does, change the dish, not the sentence.

## Step 3 — Adapted recipes

Each one is an original dish inspired by the source — a thoughtful
reimagination that serves the signature move, not a copy with tweaks.

Each recipe (shape in `menu-format.md`): a new title, a sentence or two on what
it is, ingredients scaled for the guest count (trim portions slightly when
there are many courses), complete standalone steps, times, servings = guest
count, chef's notes, what can be made ahead, and the source it was adapted from
(title and link) if there is one.

Principles:
- **Star first**: define star, supporting richness, contrasting element.
  Build richness toward the star, contrast against it.
- **Technique serves the ingredient**: "what reveals this ingredient at its
  best?", not "what makes an interesting dish?"
- **Focus, don't mask**: remove what obscures rather than add what impresses.
- **Season in layers, seal at the end**: early seasoning blossoms, late
  seasoning only corrects. Finish with a sealing element — a drop of acid,
  flaky salt, a drizzle of oil.
- **Provenance**: name the variety or quality where the dish depends on it, and
  the specific kind (region, maker, age) rather than the generic name, whichever
  country it comes from.
  Check that the user's shop sells it, or give the next best there.
- **Flavour duration and temperature** are design choices (cold mutes
  sweetness; released aroma is lost aroma).
- **Alternatives inline**: hard-to-find ingredient → a practical alternative
  in parentheses *in the instruction step where it is used*. The ingredient list keeps the primary choice.
- **Technique fallbacks**: specialist or slow technique (smoking, sous vide,
  dehydrating) → first ask whether it earns its place; if it does, keep it and
  give a simpler fallback in the same step.

## Step 4 — Courses

Group adapted recipes into courses: the dishes on the table at the same time
(each course gets one pairing later). For each: `name` (short, in the voice of the menu, see `writing.md`), `position` (1-based), `type` (the
term the menu's own cuisine uses, shared plates, or simply
starter/main/dessert), `dishes` (`recipe` title + free-text `role`: hero,
side, shared plate…), `why` (what this position sets up or resolves).

Respect user intent: if they asked for an extra starter, there is a course
for it; don't silently re-role a recipe.

## Simplicity vs. execution

Two independent axes. **Simplicity** governs *what* is on the plate —
ingredient count, technique sprawl, course count. Prefer less everywhere you
have a choice. **Execution** governs *how* each element is made, and must be
specific: the move a restaurant treats as given (mounting, straining,
shocking, tempering, resting, clarifying, mantecatura, layered seasoning), the
finishing action that locks the result, the precise temperature or timing that
actually moves the result, the sealing step. Elevation is not more steps or
more ingredients. Never use simplicity to excuse under-specified execution.

## Step 5 — Test-kitchen read → chef_notes

Re-read each recipe and ask: what single move separates a home version from a
restaurant plate? What would a restaurant kitchen do as a matter of course
that a home cook would skip? Distil that into 1–4 one-sentence `chef_notes`,
confident and practical — craft insight, not warnings. Only genuinely
non-obvious moves; a clean classical dish may need one or none. This step
writes notes only; don't revise the recipe here.

## Before you save

Taste the whole menu once more as a critic (`SKILL.md`, *Composing*, step 5),
now with the real ingredient lists side by side: that is where a repeated
garnish or a third purée shows. Then:

- Every course opens with a line or two that make you want it (`writing.md`). Its `why`, what it sets up or
  resolves, is for you to compose by, and goes into the story.
- Every recipe with a decisive move says so in a chef's note.
- Simplify: eight perfect ingredients beat fifteen with filler.

Write it into the menu document (`menu-format.md`), run
`python scripts/validate.py`, then save it.
