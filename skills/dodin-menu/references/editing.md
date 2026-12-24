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
| Another tone, or a name they don't like | everything guests read, in the new voice (`writing.md`) | `Voice` in Notes; the profile, if they mean menus in general |
| Swap a dish | course heading, in the voice of the menu, + recipe | *What did it do?* below; everything that mentions it, the drink for that course |
| Buy, skip or simplify something they were going to make | that recipe | *What did it do?* below; Timeline, Groceries, the story |
| Add a moment ("add something at the end") | **add** a section in its place | Timeline, Groceries, `Wine:` or `Drink:` line if something is poured |
| Remove a course or moment | remove it | everything that mentions it |
| Reorder / rename courses | headings and numbers | Drinks, Timeline |
| A bottle they own for one course | that course's `Wine:` or `Drink:` line | Drinks (mark it theirs), Groceries, whether its neighbours still work |
| A bottle they own, "pair the rest" | every course without a settled drink (`drinks.md` §1) | Drinks, Groceries |
| Different shop or budget | re-pick what they still have to buy, never their own bottles | Drinks, Groceries, `shop` |
| New direction | back to design | everything |

**Add means add.** The common failure is answering "add a palate cleanser"
by rewriting the list with only the palate cleanser in it. The same goes for
saving: `save_menu` replaces the whole text, so send all of it. After an edit,
check that everything that was there still is.

**What did it do?** A part that is swapped, bought or dropped had a job. Before you
edit, name it: what it did for the idea of the menu, what it brought to the course (aroma, warmth, crunch, acid,
bitterness), to the courses around it, and to the evening (a smell from the
kitchen, a pause, something to share). Then look at the replacement as it really
is at the moment it is served, after the cooking, the waiting and what it sat in:

- it still does the job: change it and say so in a line;
- it does part of it: get the rest back somewhere else, with something small that
  suits the replacement, or serve the replacement the way *it* is best. Don't make it
  imitate what it replaced;
- it can't: say what is lost and what you would do instead. The user decides.

Then read the story and the reasons per course again. A sentence about something
that no longer happens is a mistake, not a detail.

**Keep the user's choices.** Their own bottles, dishes they brought, and
things they explicitly asked for survive every regeneration.

**Going back**: Dodin keeps every version. `open_menu` with `id@N` reads an
older one; save its text to restore it. Without the connector, copy the file to
`<slug>.v<N>.md` before a big change.

**Artifacts** you made earlier don't update themselves: remake the ones the
change touches.

Report the change in a line, accurately. If validation complains, fix it
before saying it's done.
