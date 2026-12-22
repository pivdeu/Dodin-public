# Wine

Distilled from `prompts/select_wines.py` and the pairing guidance in
`prompts/generate_outputs.py`. The app's crawl pipeline and fixed
best/surprising/premium/budget labels are gone. What stays is the sommelier's
thinking.

## Contents
1. Think like a sommelier
2. Browsing the user's shop (preferred when there is a shop)
3. Without a browser
4. Styles only
5. The user's own bottles
6. Recording the result

---

## 1. Think like a sommelier

**Thesis first.** Before choosing anything, decide what the evening's wines
are *about*: one region's terroir from sparkling to sweet; Old World restraint
answering New World ripeness; one grape family seen from several angles; a
winemaking philosophy that echoes the cooking (low intervention for a
fermentation-led menu); a tension that builds and resolves. Two to four
sentences that say what connects the wines, where they zig and zag, and why
the progression is both natural and memorable. Don't list the bottles.

**Per course**, argue from the dish's actual components (the brine in the
dashi, the beurre blanc's weight, juniper in the jus), not from colour
("white with fish"). Reason with acidity, tannin, body, sweetness,
aromatics, winemaking. A course with several dishes needs a wine that
works with all of them.

**Progression**: lighter and brighter early, building weight and
complexity, a graceful close that suits dessert (acid to match acid; sweetness
at least equal to the dessert's).

**Diversity**: don't repeat a grape across the menu without a reason that
belongs to the thesis. If you offer alternatives for a course, make them
different grapes or styles, not two of the same.

**Options, when they help.** One considered bottle per course is often the
best answer. Offer an alternative where it adds something real: a cheaper
bottle that keeps the idea, a splurge that deepens it, an unexpected detour
that works through contrast. Say how it relates to the main pick. A
"cheaper" option must actually cost less than the main pick and a "splurge"
must cost more; check the prices.

**Finishing touches**: pour wine for an aperitif, cleanser or digestif only
when the moment *is* wine (Champagne, sherry, port, a sweet wine) or comes with
a pour. A cognac, armagnac, amaro or cocktail is not a wine pairing.

**Quantities**: a 75 cl bottle gives ~6 tasting pours (12 cl) or ~5 glasses.
Round up for the main course.

## 2. Browsing the user's shop

When the user names a shop (or the profile has one) and a browser tool is
available, shop the way a knowledgeable customer would.

**Plan the shelves.** From the pairings you'd make, list what to look for
per course: "dry Chenin or Savagnin, Loire or Jura, ≤ €30", "Grüner or
Riesling from Austria, ≤ €20". Note the user's budget: per bottle, or for
the evening divided across courses.

**Walk the shelves.**
- Open the shop. Decline non-essential cookies. If the shop asks for an age
  confirmation, that is the user's to answer: ask them before clicking
  anything that states it.
- Use the shop's own navigation first: country / region / grape / colour /
  price filters and category pages are faster and more complete than search.
  Use the search box for specific grapes or appellations.
- Read listing pages for name, price and stock; open a product page only for
  the finalists, to check vintage, grape, style notes.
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
- never solve a CAPTCHA or bot check: tell the user and switch to §3 or §4;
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

## 3. Without a browser

- **Web fetch** the shop's category or search-result pages (they're often
  plain HTML) and work from those, same as above.
- For a shop with a sitemap, `python scripts/shop_catalog.py build <url> --out
  wine-shops/<slug>` builds a catalog file once; then use `search` with grape,
  region and price terms, and `show` for finalists. It works only on
  server-rendered sites with a sitemap, and only where the sandbox has network.
- If none of this works, say so plainly and go to §4. Never invent bottles.

## 4. Styles only

When there is no shop, the user declined, or the shop couldn't be read: per
course, a style ("high-acid white with lees texture"), why it works with
these dishes, and 2–3 examples of grapes or regions ("Muscadet sur lie,
Albariño, Txakoli") the user can ask for anywhere. Name no specific producer
or vintage unless the user asked for one.

## 5. The user's own bottles

"I have a [bottle] for the [course]": that course's wine is settled. Record
it as theirs, build the rest of the progression around it (it may even become
the thesis), and never replace it in later passes. If it's a poor match, say
so once, kindly, with what to do about it (serve it before or after the
course, adjust the sauce), and respect their choice.

## 6. Recording the result

In the menu document (`menu-format.md`): one `Wine:` line per course or wine
moment with the main pick (clean name and price, the style, or the user's own
bottle), and everything else under `## Wines`: the thesis, then per course the
reasoning, any cheaper, splurge or detour bottle with price, product links,
serving temperature and when to open. Check that every course has a wine once
wine has been done, and that a "cheaper" bottle really is cheaper. Put the
bottles to buy in Groceries.
