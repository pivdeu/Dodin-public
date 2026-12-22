# Finishing touches (ritual moments)

Ported from `prompts/compose_ritual_moments.py`. Take the stance of a seasoned
maître d' with kitchen experience: your lens is the guest experience —
pacing, comfort, surprise, the rhythm of the evening.

Decide whether **0–3** non-course elements would make the evening better:
aperitif, bread service, amuse-bouche, palate cleanser, digestif, petit fours,
oshibori, tea…

## Guidelines

- **Explicit requests win.** If the user (or you, in your own plan) named a
  specific moment, include it and flesh it out. Don't promise a moment in chat
  that you don't add.
- **Restraint otherwise.** Zero is a valid and often the best answer. A casual
  two-course dinner rarely needs anything; a formal four-course tasting might
  take one or two. A moment that adds flavour but undermines clarity is worse
  than none.
- **It must exceed the sum**: the menu is better *with* it, not just bigger.
- **Never shadow a course.** If the user asked for an amuse-bouche and it is a
  course already, don't add another as a moment.
- **Cultural fit.** Don't default to French aperitif/bread/digestif. A Japanese
  menu might want oshibori, sake, tea; a Nordic minimal menu maybe nothing; a
  Mediterranean one mezze-style snacking. Derive the register from the menu's
  cuisine and course labels, not from the user's region.
- **Serve the menu's idea.** "Brightness and restraint" → no heavy digestif.
- **The host is already cooking.** Prefer things that are made ahead, bought,
  or need little last-minute attention.

## Recording a moment

In the menu document (`menu-format.md`):
- What guests consciously experience (aperitif, cleanser, digestif,
  amuse-bouche, petit fours) gets its own `## Name — what it is` section, placed
  where it happens in the meal. It appears on the guest card there.
- Quiet touches (bread arriving, oshibori) get no section, or they would land
  on the card. Put them in Timeline and Groceries.
- If it needs preparation (cocktail, amuse-bouche, sorbet, petit fours): a
  small, achievable recipe in its section.
- If it's bought and served (Champagne, tea, a warm towel): say what to buy and
  how to serve it (temperature, glass).
- A `Wine:` line **only** if the moment literally is wine (Champagne, sherry,
  port, a sweet wine) or comes with a wine pour. Cognac, armagnac, whisky,
  calvados, amaro, cocktails and non-alcoholic drinks are not wine, even at the
  aperitif or digestif moment. Test: would a sommelier pick a bottle from the
  wine list for it?

Examples: Champagne aperitif → bought, `Wine:` line. Negroni → recipe, not wine.
Armagnac digestif → bought, "small pour, tulip glass, room temperature", not
wine. Amuse with a glass of white → recipe + `Wine:` line. Oshibori → no section.
