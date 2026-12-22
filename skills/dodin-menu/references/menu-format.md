# The menu document

One markdown document per menu holds everything: courses, recipes, wine,
timeline, groceries. It is the only record. The Dodin connector stores exactly
this text, and its menu page, guest card and grocery list are read from it.
Without the connector the same document lives in `menus/<slug>.md`.

It grows with the menu. In ideation it is a title and a few lines; leave out
what you haven't reached. Write freely inside a section; only the shape below
matters, because the page is built from it.

```markdown
---
title: Salt, Smoke, Honey
date: 2026-11-21
guests: [Jansens, Mia]
count: 6
status: planning
shop: Vinotheek
---
# Salt, Smoke, Honey
> Every course finishes on something preserved: brine, smoke or fermented honey.

## Aperitif — Grower Champagne
Wine: Extra brut blanc de blancs (€38)

Well chilled, in white-wine glasses.

## 1. Coquille — Raw scallop, kohlrabi kimchi, brown-butter dashi
Wine: Muscadet sur lie, Domaine de l'Ecu Granite (€19.50)

Opens cold and acidic, so the palate is awake before the richer courses.

### Raw scallop, kohlrabi kimchi, brown-butter dashi
Serves 6 · 40 min + 20 min · kimchi and dashi the day before
Adapted from [Scallop crudo](https://…)

- 6 hand-dived scallops
- 1 kohlrabi
- 60 g unsalted butter

1. The day before, julienne the kohlrabi…
2. …

> Keep the dashi below a simmer: boiled katsuobushi turns bitter.

## Wines
The thesis in 2–4 sentences. Per course: why this wine, alternatives, serving
temperature, when to open, product links. Mark the user's own bottles here.

## Timeline
### The day before
- Make the kimchi and the dashi.
### During service
- Warm the bread; slice the scallops; pour the dashi at the table.

## Groceries
### Fishmonger
- [ ] 6 hand-dived scallops
### Greengrocer
- [ ] 1 kohlrabi

## Notes
The brief and constraints, the direction chosen, decisions worth remembering.
After the dinner: what worked, what guests said.
```

**One recipe to keep** is a menu with a single course: the dish as the title,
`count` for the servings, `status: served` if they have made it and otherwise
`idea`, `## 1. Dessert — Lemon tart` (or whatever course it
is), and the recipe under its own `### Lemon tart` heading. Leave out the rest: no tagline, wine, timeline or
groceries unless the user wants them.

## What the shape means

- **Front matter.** `title`; `date` as `2026-11-21` (leave it out if unknown);
  `guests` are names, for finding "the Jansens" later; `count` is everyone
  at the table, the host included; `status` is `idea`, `planning`, `ready` or
  `served`; `shop` is the wine shop. Only write what you know.
- **`## 1. Name — dishes`** is a course. Name and dishes go on the guest card
  as written.
- **`Wine:`** on its own line, one per course, is the wine on the card. Prices
  are left off the card. Put reasoning and alternatives under `## Wines`.
- **Any other `##` section** goes on the guest card as a moment between the
  courses, in document order: an aperitif, a palate cleanser, a digestif. So a
  touch guests shouldn't read about (bread arriving, warm towels) goes in
  Timeline and Groceries, not in a section of its own.
- **Never on the card:** `Wines`, `Timeline`, `Groceries`, `Notes`, `About`.
  Keep those five headings in English whatever the language of the menu, or
  they end up on the card. (`Tijdlijn` and `Boodschappen` also work.)
- **`### Dish`** inside a course starts a recipe: servings and times, the
  source if you really used one, ingredients as `-` lines, numbered steps, and
  chef's notes as `>` lines.
- **Groceries** are `- [ ]` lines under `###` groups that match how the user
  shops. Each line can be ticked on the menu page.

`python scripts/validate.py FILE` checks the mechanical slips.
