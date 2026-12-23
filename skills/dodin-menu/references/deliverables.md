# Deliverables

The menu is the product, and these are its parts. They all come **from the menu
document** (`menu-format.md`), never from memory: finish the document first.

**With the Dodin connector**, the saved menu is the deliverable. `show_menu` puts its card
in the chat; the page behind its link does the rest. That page
shows the recipes, the timeline, a grocery list whose ticks sync between phones,
and the guest card with its own link and PDF. Save with `status: ready`, which is only for a menu the user has agreed to wrap up, show the card, give the link once, offer to show
the groceries in the chat so they can tick what they have, and
don't make artifacts of the same content: they would be copies that go stale.
Make one only for something the page doesn't do, such as a card in a style the
user asks for.

**Without it**, build the parts as **artifacts** where the environment supports
them (pages the user can view, print, restyle and choose to share), otherwise as
files next to the menu. `python scripts/render.py menus/<slug>.md` makes a plain
guest card.

## What to make

The set below is the default; adapt it to the user. A casual dinner may only
need the host pack; a wedding may want the card in three languages.

### 1. Guest menu (for the table)
What the guests see. One page that prints cleanly on A4/A5 (`@page` CSS, no
UI chrome in print).
- Course names and the dishes, in order; guest-visible moments in their
  place if the user wants them; the drink per course (the main bottle's clean
  name, the user's own bottle, or the style if no bottles).
- No recipe detail, no prices, no season or month.
- **House style** unless the user asks for something else: centred,
  generous whitespace, a quiet serif (Cormorant Garamond / Georgia) at modest
  sizes, warm near-black text (#1A1410), drink lines smaller and grey-brown
  (#6B6560), title optional. Restraint on the card as on the plate.
- The user may ask for any style ("bistro chalkboard", "risograph",
  "match my invitation"). Do it; keep it legible and printable.

### 2. Recipes (for the cook)
Every recipe in course order (and moment recipes), each with ingredients for
the guest count, steps, times, **chef's notes** prominent (the move that
makes the dish), what can be made ahead, and attribution with a link to the
source it was adapted from. Easy to read on a phone propped on the counter:
large type, one recipe per screen or print page.

### 3. Host pack: timeline + grocery list
- **The story** (`## About`, one or two short paragraphs): the idea, how the
  meal moves from first bite to last, why it belongs at this table. Like a chef
  introducing the evening to friends: warm, confident, concrete. Every sentence
  names something you can taste or a reason; cut the ones that only decorate.
- **Timeline** in blocks: "2 days before", "The day before", "Morning of",
  "2–3 hours before", "1 hour before", "30 minutes before", "During service".
  Make-ahead first; where seasoning goes in and the final sealing touch;
  coordination (oven temperatures, hob space, fridge space, what rests while
  what cooks); critical timings; plating. Weave in every moment, including
  invisible ones (chill what is poured cold, warm the bread, set out the
  glasses). Where a recipe offers a shortcut, note the time it saves.
- **Grocery list**: every ingredient from every recipe, merged (olive oil
  once, total quantity), named as shops in the user's region label it,
  alternatives in parentheses ("200 g <first choice> (or <alternative>)"), grouped the way the user shops. Items from moments (tea,
  bread, butter). Drinks with quantities (bottles from the shop with links, or
  styles). Interactive tick-boxes are welcome.

Check the grocery list against the recipes before you present it: every
ingredient of every recipe appears, quantities add up, nothing is listed twice.

### 4. Drinks card (when there are pairings)
The thesis, then per course the bottle(s) with price and link (or the style
and examples), the reasoning, serving temperature and when to open or decant.
Mark the user's own bottles as theirs.

## Presenting

Finish the document, then reply in a few lines: the card and the link, or what you made, the
one or two things the host must know before shopping, an invitation to change anything.
Don't paste their contents into chat. Publishing or sharing is the user's
choice; offer it, don't do it unasked if the environment makes pages public.
