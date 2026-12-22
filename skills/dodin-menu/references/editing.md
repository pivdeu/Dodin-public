# Changing things after the design

Distilled from the app's patch / revise / pairing tools. The principle:
**change the smallest thing that does the job, in the menu document first,
then refresh only what depends on it.**

Read the document before discussing or changing anything: `open_menu` with the
Dodin connector, otherwise `menus/<slug>.md`. Don't work from memory of what
you made; the user may have changed it elsewhere.

| The user asks | Change in the document | Then check |
|---|---|---|
| A word, a typo, a sentence | that text | the same name elsewhere |
| Add/remove a grocery item | Groceries | nothing else |
| Tweak a recipe | that recipe | Groceries, Timeline if timing changed |
| Swap a dish | course heading + recipe | everything that mentions it, wine for that course |
| Add a moment ("add an armagnac at the end") | **add** a section in its place | Timeline, Groceries, `Wine:` line only if it is wine |
| Remove a course or moment | remove it | everything that mentions it |
| Reorder / rename courses | headings and numbers | Wines, Timeline |
| A bottle they own for one course | that course's `Wine:` line | Wines (mark it theirs), Groceries wine line |
| Different shop or budget | re-pick bottles for affected courses | Wines, Groceries wine line, `shop` |
| New direction | back to design | everything |

**Add means add.** The common failure is answering "add a palate cleanser"
by rewriting the list with only the palate cleanser in it. The same goes for
saving: `save_menu` replaces the whole text, so send all of it. After an edit,
check that everything that was there still is.

**Keep the user's choices.** Their own bottles, dishes they brought, and
things they explicitly asked for survive every regeneration.

**Going back**: Dodin keeps every version. `open_menu` with `id@N` reads an
older one; save its text to restore it. Without the connector, copy the file to
`<slug>.v<N>.md` before a big change.

**Artifacts** you made earlier don't update themselves: remake the ones the
change touches.

Report the change in a line, accurately. If validation complains, fix it
before saying it's done.
