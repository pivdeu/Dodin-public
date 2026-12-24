# Ideation: directions and inspiration

Distilled from `prompts/plan_discovery.py`, `propose_directions.py`,
`select_recipes.py` and `agent/lenses.py`.

## Reading the brief

- **Recipes the user brings** are on the menu, adapted as needed, even when
  they clash with a constraint (keep the form, change what breaks the rule). Links "for inspiration" are context, not courses.
- **Course count**: what the user asked for. Add a course only if the meal
  would be obviously incomplete (all savoury, nobody said "no dessert").
  Don't default to five; 3–5 is typical for a tasting menu.
- **What's missing**: across what you have, check the five pillars (acid,
  fat, bitter, sweet, umami; watch bitterness in rich menus), volume and
  weight, textures, techniques, cuisine coherence. Gaps are specific: "a cold,
  acidic opener against the rich main", not "something light".

## Directions

Offer two or three directions that are **genuinely different territories**,
not three versions of one idea, and not three famous dishes with sides. Each has
a name that invites (`SKILL.md`, step 6), an idea people can taste, in one sentence for
yourself, one line per course, and why it fits this table. At least one comes out of a lens (below). If two directions
could swap names, or an idea is only a way of serving ("everything at room
temperature"), it isn't a direction yet.

- When a direction centres on a technique, the technique should reveal the
  ingredient at its best, not show off.
- When it departs from a classical pairing, know the structure it keeps.
- Ingredient and moment: what is especially good right now; what the
  weather and occasion want.
- The region decides what's in the shops, not which cuisine to cook. The
  user's dishes set the lineage.

**Lenses and dice, every time.** (With the Dodin connector, `start_menu` does steps 1
and 4.) Left alone, you return to the same few good
ideas. Chance is what gets you out, so use it for every new menu, before you have
a favourite:

A cuisine in a lens is a way of thinking about flavour, not a destination. Take how it
balances, layers, sours or preserves, and use that on what this cook can get. A menu of its
famous dishes is a tour, however well cooked, and anyone could have planned it.

1. `python scripts/lenses.py` deals three random lenses, each combining two of: a
   technique, a culture, a structure, a texture, a flavour axis. With each comes a starting
   point per course: what the starter and dessert are made from, and how the main is served.
2. Privately write one direction per lens, letting it reshape the whole menu. Add one
   without a lens only when the user's own words or past dinners give it to you. What you
   come up with unprompted feels fresh, and is the same every time.
3. Give each at least three starters, mains and desserts, in the order you thought of them (`SKILL.md`, step 3).
4. Put them in a file as `[{"label": …, "concept": …, "lens": … or null, "starters": […], "mains": […], "desserts": […]}]` and
   run `python scripts/lenses.py --pick FILE`. It draws one, from the lens-driven ones, and
   dishes for each: never your first thought.

The drawn direction is one of those you show, worked out with as much care as the
others; if the user wants a finished menu straight away, it *is* the menu. Set it
aside only if it breaks something the user asked, and then draw again. The lens is
scaffolding: let its logic show in the food, and don't mention lenses or dice. Recommend it.
If you can't do that honestly, it isn't good enough yet: improve it. If a lens contradicts the user, take its
spirit; the user wins.

## Searching for inspiration

Use the host's web search. Search *before* you have settled on the dishes: a
search for a dish you already chose only confirms it. Open the page of a recipe
you build on; a search result shows its name, not how it works.

**Make queries a food editor would type**: concrete ingredient, technique,
cuisine, chef or pairing. Never vibe-words ("surprising", "unexpected",
"unusual", "creative", "unique", "elevated"): they find pages that *call
themselves* surprising.

Patterns that find non-obvious results, to fill in from your own direction:
- chef: `<ingredient> <a chef known for unusual work with it>`
- another cuisine's logic: `<cuisine> <ingredient> tasting menu`
- technique-first: `<technique rarely used on it> <ingredient> recipe`
- unexpected role: `<ingredient> <a course it almost never appears in>`
- pairing: `<ingredient> <an ingredient it is rarely seen with>`

**Language**: search a cuisine in its own language (French dessert → French).

**Sources**: prefer serious sites (Serious Eats, NYT Cooking, Bon Appétit,
Food52, Epicurious, chefs' own sites, the cuisine's own respected sites)
and single-recipe pages over roundups.

A few searches are usually enough (2–4). Stop when you have what you need.

**Attribution is real or absent.** Name a source only if you found it in a
search result or opened it. If the idea is your own, say nothing about a
source. When a page is paywalled or won't load, use what the search result
showed, or `python scripts/fetch_recipe.py URL --out sources/`
(reads the recipe data many sites embed), or move on.

## Presenting

Short, but with the reason to want it. The directions, each with
its story in two or three sentences, which one you would cook and why, then one question: which one, or what to change.
Write each in its own voice (`writing.md`): course lines as they would stand on its card.
If you asked questions about the occasion, ask them in the same message,
not before. With the Dodin connector, `show_directions` puts names, stories and courses in the
chat side by side; then the reply is only your favourite, the reason, and the question. When the
user's next message is just the name of a direction, they chose it: go on to compose it.
