# The menu document

One markdown document per menu holds everything: courses, recipes, drinks,
timeline, groceries. It is the only record. The Dodin connector stores exactly
this text, and its menu page, guest card and grocery list are read from it.
Without the connector the same document lives in `menus/<slug>.md`.

It grows with the menu. In ideation it is a title and a few lines; leave out
what you haven't reached. Write freely inside a section; only the shape below
matters, because the page is built from it.

```markdown
---
title: <name of the menu>
date: 2026-11-21
guests: [<name>, <name>]
count: 6
status: planning
shop: <where the drinks come from>
---
# <name of the menu>
> <what kind of meal is waiting, in one sentence>

## <Moment> — <what it is>
Wine: <wine> (€<price>)

<what it does for the evening, and how to serve it>

## 1. <Course> — <the dishes, as guests read them>
Drink: <what is poured, if it isn't wine> (€<price>)

<one to three sentences that make you look forward to it; not what is in it or how it is served>

### <Dish>
Serves 6 · <work> min + <cooking> min · <what can be made ahead>
Adapted from [<title of the source>](<link>)

- <quantity> <ingredient>
- <quantity> <ingredient>

1. <step>
2. <step>

> <the move that makes this dish>

## About
<the story of the menu, for the host: the idea, the arc, why it belongs here>

## Drinks
<the thesis in 2–4 sentences; per course: why this one, alternatives, serving
temperature, when to open, product links; the user's own bottles marked>

## Timeline
### The day before
- <task>
### During service
- <task>

## Groceries
### <Shop or shelf>
- [ ] <quantity> <ingredient>

## Notes
<the brief and constraints (who doesn't eat what and how strictly, never why), the flavour idea, the direction chosen, decisions worth remembering;
after the dinner: what worked, what guests said>
```

**One recipe to keep** is a menu with a single course: the dish as the title,
`count` for the servings, `status: served` if they have made it and otherwise
`idea`, `## 1. <Course> — <Dish>`, and the recipe under its own
`### <Dish>` heading. Leave out the rest: no tagline, drinks, timeline or
groceries unless the user wants them.

## What the shape means

- **`title` and the `>` line under it** are an invitation: what this meal is, for
  someone who hasn't cooked it. Not the occasion, the guests or how it is served, and not
  your flavour idea spelled out. That one goes in `Notes`, as `- Idea: …`, so that later changes
  can be tested against it. The voice of the card goes there too, as `- Voice: …`.
- **The first lines of a course** tempt, before its recipes. No components, no logistics, no diets.
- **Front matter.** `title`; `date` as `2026-11-21` (leave it out if unknown);
  `guests` are names, for finding "the Jansens" later; `count` is everyone
  at the table, the host included; `status` is `idea` (a sketch), `planning` (composed, recipes or drinks in the
  making), `ready` (wrapped up, with timeline and groceries) or `served`; `shop` is where the drinks come from. Only write what you know.
- **`## 1. Name — dishes`** is a course. Name and dishes go on the guest card
  as written, so they are written to tempt (`writing.md`), not to sum up the recipes below.
- **`Wine:`**, or **`Drink:`** for anything else, on its own line, one per course,
  is what the card says is poured. If there is a second choice, such as an
  alcohol-free one, put both on that line. Prices
  are left off the card. Only what is poured: guests read this line. Put reasoning and alternatives under `## Drinks`.
- **Any other `##` section** goes on the guest card as a moment between the
  courses, in document order: an aperitif, a palate cleanser, a digestif. So a
  touch guests shouldn't read about (bread arriving, warm towels) goes in
  Timeline and Groceries, not in a section of its own.
- **Never on the card:** `Drinks` (or `Wines`), `Timeline`, `Groceries`, `Notes`, `About`.
  Keep those headings in English whatever the language of the menu, or
  they end up on the card. (`Tijdlijn` and `Boodschappen` also work.)
- **`### Dish`** inside a course starts a recipe: servings and times, the
  source if you really used one, ingredients as `-` lines, numbered steps, and
  chef's notes as `>` lines.
- **Groceries** are `- [ ]` lines under `###` groups that match how the user
  shops. Each line can be ticked on the menu page.

`python scripts/validate.py FILE` checks the mechanical slips.
