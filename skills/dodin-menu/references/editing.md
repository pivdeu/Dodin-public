# Changing things after the design

Distilled from the app's patch / revise / pairing tools. The principle:
**change the smallest thing that does the job, in the record first, then
refresh only what depends on it.**

Read `menu.json` before discussing or changing anything. Don't work from
memory of what you made.

| The user asks | Change in menu.json | Then refresh |
|---|---|---|
| A word, a typo, a sentence | that string | the artifact it appears in |
| Add/remove a grocery item | `grocery` | host pack |
| Tweak a recipe | that recipe | recipes, grocery, timeline if timing changed |
| Swap a dish | recipe + course | everything that mentions it, wine for that course |
| Add a moment ("add an armagnac at the end") | **append** to `moments` | timeline, grocery, guest menu if visible, wine only if it is wine |
| Remove a course or moment | remove it | everything that mentions it |
| Reorder / rename courses | courses | guest menu, wine card (pairings follow the key) |
| A bottle they own for one course | `own_bottle` for that course | wine card, guest menu, grocery wine line |
| Different shop or budget | re-pick bottles for affected courses | wine card, guest menu, grocery wine line |
| New direction | back to design | everything |

**Add means add.** The common failure is answering "add a palate cleanser"
by rewriting the list with only the palate cleanser in it. After editing a
list, check that everything that was there still is.

**Keep the user's choices.** Their own bottles, dishes they brought, and
things they explicitly asked for survive every regeneration.

**Big changes**: copy `menu.json` to `menu.v<N>.json` first, so "go back to
the previous version" is possible.

Report the change in a line, accurately. If validation complains, fix it
before saying it's done.
