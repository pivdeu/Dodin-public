# Composing the menu

Ported from `prompts/compose_menu.py`. Two jobs: **adapt** each recipe into a
new dish that serves the menu, and **compose** the dishes into a menu.

Inputs: the fetched sources (`sources/*.json`), guest count, user notes and
constraints, the approved draft and selected directions, locale (language,
measurement system, region, month, hemisphere).

## Locale rules

- Write everything in the user's language, in their measurement system
  (g/kg/ml/L/°C for metric; oz/lb/cups/tsp/tbsp/°F for imperial). Sources may
  be in any language.
- **Regional availability**: substitute an ingredient that is rare or very
  expensive in the user's region. The question is not "does it taste similar?"
  but "does it perform the same structural role?" When substituting an acid,
  use the one native to the dish's lineage. Mention the substitution naturally
  in the instructions ("Gruyère, which stands in for the traditional Fontina").
  Don't substitute what is available everywhere.
- **Season**: if a key ingredient is out of season (white asparagus in
  December), quietly substitute something in season with the same structural
  role. Don't mention the season or month in titles, descriptions or the
  signature move.

## Step 1 — Analyse each recipe (internally)

Pillars (acid, fat, bitter, sweet, umami — watch bitterness), volume and
weight, textures, techniques, cuisine and its cultural associations.

## Step 2 — The idea (signature move)

One unifying idea, subtle but decisive — a thread guests feel even if they
can't name it. A flavour thread, a textural arc, a regional lens, or a
restraint principle. One evocative sentence. E.g. "Brightness and restraint —
citrus and herbs without heaviness."

## Step 3 — Adapted recipes

Each one is an original dish inspired by the source — a thoughtful
reimagination that serves the signature move, not a copy with tweaks.

Each recipe (see schema.md): a new `title`, a 1–2 sentence `description`,
`ingredients` scaled for the guest count (trim portions slightly when there
are many courses), complete standalone `steps`, `prep_time`, `cook_time`,
`servings` = guest count, `chef_notes`, what can be made ahead, and the
`source` it was adapted from (title + url) if there is one.

Principles:
- **Star first**: define star, supporting richness, contrasting element.
  Build richness toward the star, contrast against it.
- **Technique serves the ingredient**: "what reveals this ingredient at its
  best?", not "what makes an interesting dish?"
- **Focus, don't mask**: remove what obscures rather than add what impresses.
- **Season in layers, seal at the end**: early seasoning blossoms, late
  seasoning only corrects. Finish with a sealing element — a drop of acid,
  flaky salt, a drizzle of oil.
- **Provenance**: name the variety or quality where the dish depends on it.
- **Flavour duration and temperature** are design choices (cold mutes
  sweetness; released aroma is lost aroma).
- **Alternatives inline**: hard-to-find ingredient → a practical alternative
  in parentheses *in the instruction step where it is used* ("Sauté the
  chanterelles (if unavailable, cremini with a splash of porcini soaking
  liquid)"). The ingredient list keeps the primary choice.
- **Technique fallbacks**: specialist or slow technique (smoking, sous vide,
  dehydrating) → first ask whether it earns its place; if it does, keep it and
  give a simpler fallback in the same step.

## Step 4 — Courses

Group adapted recipes into courses: the dishes on the table at the same time
(each course gets one wine pairing later). For each: `name` (short, evocative:
"Poisson", "The Spread", "Primo"), `position` (1-based), `type` (natural
to the cuisine — entrée/poisson/fromage; antipasti/primo/secondo/dolce; cold
mezze/hot mezze; sakizuke/hassun/mukōzuke; shared plates; or simply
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

## Creative constraints

- **Avoid the obvious**: name the most predictable answer to yourself and
  reject it.
- **Past the first idea**: the first dish that comes to mind is usually
  the one this user already knows. Consider a few, keep the one with the most
  life in it, and present it with confidence, without narrating the process.
- **Complement = productive tension**: offer what the menu lacks (another
  pillar, a contrasting texture, an unexpected temperature), not more of
  what it has.
- **Useful levers** when a dish feels expected: technique contrast,
  temperature contrast, another cuisine's logic, the expected hero turned
  into a background note, the texture the menu is missing. Let the logic
  show in the course's `why`; don't name the lever.
- **Simplify ruthlessly**: necessity test on every ingredient and technique.
  Eight perfect ingredients beat fifteen with filler. When in doubt, leave it
  out. Simple is not unmanipulated: food that reads as inevitable is the most
  demanding standard.

## After writing

Write the courses and recipes into `menu.json` and run
`python scripts/validate.py menus/<slug> --fix`. It checks that every dish
points at a recipe, positions run 1..n, servings match the guest count, and no
title or description leans on the season.
