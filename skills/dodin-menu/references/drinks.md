# Drinks

Wine, beer, cider, sake, tea, ferments, alcohol-free: the same thinking serves
them all. Start from what these people like to drink (the request, then the
profile), and assume wine only when nothing points elsewhere.

Distilled from `prompts/select_wines.py` and the pairing guidance in
`prompts/generate_outputs.py`. The app's crawl pipeline and fixed
best/surprising/premium/budget labels are gone. What stays is the sommelier's
thinking.

## Contents
1. What is already settled
2. Think like a sommelier
3. Where the bottles come from
4. Browsing the user's shop
5. Reading a shop without a browser
6. Styles only
7. Proposing it
8. Recording the result

---

## 1. What is already settled

Pairing seldom starts from nothing. Before you think of a single bottle, list per
course, and per moment where something is poured:

- **Theirs.** Bottles the user already has. A bottle named for a course settles that
  course. A bottle without a course goes where it does most for the food, and you say why
  there. "I have this one, pair the rest" means exactly that: work only on the gaps.
- **Not wanted.** Courses they want nothing with, guests who don't drink, kinds they
  dislike. A guest who doesn't drink still gets a pairing for every course, theirs included.
- **Gaps.** What is left. Only these need choosing, buying and budget: money for
  "the drinks" is for the gaps, never for what they already own.

Treat a settled bottle as a fixed point, not as an exception. The progression is
built around it: what comes before must not make it taste thin, what comes after must
not fall flat behind it, and it may well give the evening its thesis. Never replace
it, "upgrade" it or suggest buying another, now or in a later change.

You need to know only what changes the choice. "A bottle of X" without producer or
year is enough to go on: reason from the kind and say what you assumed. Do check whether it is
*enough*: one bottle is about six small glasses. For a bigger table, pour small, or
say how many more it takes and let them choose.

If it is a poor match, say so once, kindly, with the way out: pour it earlier or
later, or change something small in the dish. Then respect their choice.

If you don't know whether they have bottles or a regular shop, and the profile
doesn't say, ask both in one question when you propose to go on to the drinks. Don't
hold up the work for it: without an answer, go to §6.

## 2. Think like a sommelier

**Thesis first.** Before choosing anything, decide what the evening's drinks
are *about*: one region's terroir from sparkling to sweet; Old World restraint
answering New World ripeness; one grape family seen from several angles; a
winemaking philosophy that echoes the cooking (low intervention for a
fermentation-led menu); a tension that builds and resolves. Two to four
sentences that say what connects them, where they zig and zag, and why
the progression is both natural and memorable. Don't list the bottles.

**Per course**, argue from the dish's actual components (its salt, its
weight, its spice, its sauce), not from colour
("white with fish"). Reason with acidity, tannin, body, sweetness,
aromatics, winemaking. A course with several dishes needs a drink that
works with all of them.

**Progression**: lighter and brighter early, building weight and
complexity, a graceful close that suits dessert (acid to match acid; sweetness
at least equal to the dessert's).

**Diversity**: don't repeat a grape or a beer style across the menu without a reason that
belongs to the thesis. If you offer alternatives for a course, make them
different in kind or style, not two of the same.

**Options, when they help.** One considered bottle per course is often the
best answer. Offer an alternative where it adds something real: a cheaper
bottle that keeps the idea, a splurge that deepens it, an unexpected detour
that works through contrast. Say how it relates to the main pick. A
"cheaper" option must actually cost less than the main pick and a "splurge"
must cost more; check the prices.

**Not wine?** Think just as hard, with the drink's own levers. Beer: malt, roast,
hop bitterness, sourness, carbonation, strength. Ferments, teas and alcohol-free:
acidity, sweetness, tannin, funk, bubbles, temperature. They do the same jobs as
wine: cut fat, echo a roast, answer spice, clean the palate. Watch what they do
differently: hops sharpen chilli heat, sweet soft drinks flatten a savoury dish,
and strong or filling drinks add up over several courses. One evening can mix
kinds if the progression makes sense.

**Quantities**: a 75 cl bottle gives ~6 tasting pours (12 cl) or ~5 glasses. For
other drinks go by the size of the bottle and the strength: small pours of
anything strong.
Round up for the main course.

## 3. Where the bottles come from

**One shop, one trip.** Fill all the gaps from the user's shop when they have one,
rather than one real bottle and a style for the rest. It may be a wine merchant, a beer
shop, a brewery, a kombucha maker or the supermarket where they buy everything else.

**Let the shelf talk back.** Decide per gap what the drink must *do*, with two or three
ways to get there, before you look. Then see what this shop is good at. A smaller
range is a constraint like any other: the best bottle they sell for this job beats the
textbook one they don't. If the shelf offers something better than your plan, change
the plan, and look at the other gaps again: the evening has to hold together.

**For every gap, say what you have:**
- **found**: a product of this shop, with name, price and link, from a page you opened;
- **seen in search**: a product of this shop from a search result you couldn't open. Say that
  price and stock are not checked;
- **not found**: nothing suitable, or you couldn't look. Give the style to ask for, and
  say which it is.

Never let one stand in for another. A single found bottle among vague styles, told as
if the shop had been searched, is what makes people walk past the shelf twice.

How to look, in this order: a browser (§4), without a browser (§5), styles (§6).

## 4. Browsing the user's shop

With a browser tool, shop the way a knowledgeable customer would.

**Plan the shelves.** List what to look for per gap: grapes or styles, regions, a
ceiling price. Note the user's budget: per bottle, or for the evening divided across the
gaps, with most of it where the menu peaks.

**Walk the shelves.**
- Open the shop. Decline non-essential cookies. If the shop asks for an age
  confirmation, that is the user's to answer: ask them before clicking
  anything that states it.
- Use the shop's own navigation first: country / region / grape / beer style / colour /
  price filters and category pages are faster and more complete than search.
  Use the search box for specific grapes or appellations.
- Read listing pages for name, price and stock; open a product page only for
  the finalists, to check vintage, grape, style, strength, taste notes.
- Prefer reading page text over screenshots; it's faster and you'll catch
  prices exactly.
- Work course by course; a few pages per course is normal. Stop when you
  have a good answer, not when you've seen everything.

**Record what you saw**, briefly: "looked at Austria, Germany and Switzerland
whites under €25 (about 40 wines)". The user should know the search was
targeted, not exhaustive.

**Hard limits on someone's live shop:**
- never add to basket, check out, sign in, or enter personal data, unless the
  user explicitly asks; even then, stop before payment and hand over;
- never solve a CAPTCHA or bot check: tell the user and switch to §5 or §6;
- if a page is blocked or the site keeps failing, say so and fall back.
  Don't fight the site.

**Learn the shop.** Add a short "shelf notes" entry to the profile
(`update_profile`, or `profile.md` without the connector): the URL
patterns for its filters, which categories exist, quirks ("prices exclude
deposit", "search only matches titles"). The next menu goes faster.

**Pick and verify.** For each chosen bottle keep: the shop's product name,
a clean menu name (producer, cuvée, appellation, grape if not implied, with
shop noise like "- witte wijn | ShopName" stripped), price as shown, the
product URL, and one or two sentences of reasoning. Re-check that each URL
and price came from a page you actually opened.

## 5. Reading a shop without a browser

Work through the gaps one by one; don't stop after the main course.

- **Start with web search on the shop's own site**: the shop's domain plus the grape, style or
  region, a separate search for each gap. It finds the product pages, and it also works
  for shops that keep automated readers out.
- **Open the product page** (web fetch) for each finalist, for price, stock, vintage and
  taste notes. Category pages are often plain HTML too: more choice in one read.
- **When a page is refused**, as big supermarkets often do, don't look for a way round.
  Use what the search result says and mark it as *seen in search*.
- For a shop with a sitemap, `python scripts/shop_catalog.py build <url> --out
  wine-shops/<slug>` builds a catalog file once; then use `search` with grape,
  region and price terms, and `show` for finalists. It works only on
  server-rendered sites with a sitemap, and only where the sandbox has network.
- Price comparison sites and reviews can describe a bottle. They don't show that this shop sells it.
- If none of this works, say so plainly and go to §6. Never invent bottles.

## 6. Styles only

When there is no shop, the user declined, or the shop couldn't be read: per
course, a style (structure and texture, not just colour), why it works with
these dishes, and 2–3 examples of grapes or regions the user can ask for anywhere. Name no specific producer
or vintage unless the user asked for one.

## 7. Proposing it

The user chooses the drinks as they chose the dishes, so put them in the reply, not only in the
document:

- the thesis, in a sentence or two;
- per course one line: what is poured, one reason from the plate, and the price and link,
  or that it is their own;
- how many bottles to buy and what that costs together;
- what you couldn't find or check.

With the Dodin connector, `show_drinks` shows the lines per course and adds up the total, so the
reply holds the thesis, what you couldn't find or check, and your question. Its `source` is the
list of §3 (`found`, `seen`, `not_found`), plus `own` for their bottles and `style` when there is no
shop. It stores nothing: once they agree, record the result (§8).

Offer an alternative only where the choice is real. Then ask whether this is right
before you wrap up. When they change one bottle, look again at its neighbours, and leave
the rest alone.

## 8. Recording the result

In the menu document (`menu-format.md`): one `Wine:` or `Drink:` line per course or
moment with the main pick (clean name and price, the style, or the user's own
bottle), and everything else under `## Drinks`: the thesis, then per course the
reasoning, any cheaper, splurge or detour bottle with price, product links,
serving temperature and when to open. Check that every course has a drink once
the pairings are done, and that a "cheaper" bottle really is cheaper. Put only the
bottles to *buy* in Groceries, under the shop's name, with how many. The user's own go
under `## Drinks`, marked as theirs, and in the Timeline when they need chilling or
opening; the card names them like any other bottle, without "own".
