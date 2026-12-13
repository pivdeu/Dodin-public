# menu.json: the working record

One file per menu, `menus/<slug>/menu.json`. It is working data for keeping
the deliverables consistent, not a contract. Add fields when useful; leave out
sections you haven't reached. Every artifact is built from this file.

```json
{
  "context": {
    "phase": "ideate | design | refine | finish",
    "language": "en",
    "units": "metric",
    "region": "Amsterdam, Netherlands",
    "date": "2026-12-19",
    "guest_count": 6,
    "occasion": "Saturday dinner with old friends",
    "constraints": ["one guest eats no red meat"],
    "user_request": "the user's own words"
  },
  "directions": [
    {"label": "Coast to forest", "idea": "…", "chosen": true}
  ],
  "title": "Salt, Smoke, Honey",
  "idea": "One sentence: the thread through the meal (the app's 'signature move').",

  "courses": [
    {
      "key": "c1",
      "name": "Coquille",
      "position": 1,
      "type": "entrée",
      "dishes": [{"recipe": "Raw Scallop, Kohlrabi Kimchi, Brown-Butter Dashi", "role": "hero"}],
      "why": "What this course sets up or resolves in the arc."
    }
  ],

  "recipes": [
    {
      "title": "Raw Scallop, Kohlrabi Kimchi, Brown-Butter Dashi",
      "description": "1–2 sentences",
      "ingredients": [{"item": "hand-dived scallops", "quantity": "6", "unit": ""}],
      "steps": ["…"],
      "prep_time": "40 min",
      "cook_time": "20 min",
      "servings": 6,
      "chef_notes": ["The move that makes this dish."],
      "make_ahead": "kimchi and dashi the day before",
      "source": {"title": "Scallop crudo", "url": "https://…"}
    }
  ],

  "moments": [
    {
      "key": "m1",
      "name": "Grower Champagne",
      "when": "before_meal | with_courses | between_courses | after_meal",
      "position": "after course 2",
      "why": "…",
      "guest_visible": true,
      "serve": "how to buy/serve it, if no recipe",
      "recipe": "title of an entry in recipes, if it needs one",
      "is_wine": true
    }
  ],

  "wine": {
    "thesis": "2–4 sentences.",
    "shop": {"name": "…", "url": "…", "browsed": "Austria/Germany whites ≤ €25, ~40 wines"},
    "pairings": [
      {"for": "c1", "style": "saline, high-acid white with lees", "why": "…", "examples": ["Muscadet sur lie", "Albariño"]},
      {"for": "c2", "bottles": [
        {"role": "main", "name": "raw shop title", "clean_name": "Domaine Huet Le Haut-Lieu Vouvray Sec 2020",
         "price": "€36.00", "url": "https://…", "why": "…"},
        {"role": "cheaper", "clean_name": "…", "price": "€19.50", "url": "…", "why": "…"}
      ]},
      {"for": "c3", "own_bottle": {"name": "Borgogno Barolo 2016", "note": "decant 2 h"}}
    ]
  },

  "description": "2–3 paragraphs for the host / the invitation",
  "timeline": {"summary": "…", "blocks": [{"when": "The day before", "tasks": ["…"]}]},
  "grocery": {"Produce": ["1.2 kg celeriac"], "Fish & meat": [], "Dairy & eggs": [], "Pantry": [], "Wine": []},
  "artifacts": {"guest_menu": "link or file", "recipes": "…", "host_pack": "…"}
}
```

Notes
- `key`s (`c1`, `m1`) are added by `validate.py --fix`; `wine.pairings[].for`
  may use a course name and `--fix` turns it into the key.
- Bottle `role`: `main` (one per course with bottles), and optionally
  `cheaper`, `splurge`, `detour`. Prices must agree with the role.
- Grocery categories are free: organise them the way the user shops
  (by market stall, by shop, by aisle). The four above are a default.
- `own_bottle` pairings are the user's and are never overwritten.

Mapping to the app's models (`backend/models/schemas.py`), for import if
ever needed: `idea`→`signature_move`, `recipes`→`adapted_recipes`
(`steps`→`instructions`), `courses[].type`→`course_type`,
`dishes[].recipe`→`recipe_title`, `courses[].why`→`why_it_works`,
`moments`→`ritual_moments` (`when`→`timing`, `serve`→`suggestion`,
`is_wine`→`pair_wine`), `wine.pairings`→`wine_pairings` / `wine_selections`,
`wine.thesis`→`wine_narrative`, `timeline`→`instructions`, `grocery`→`grocery_list`.
