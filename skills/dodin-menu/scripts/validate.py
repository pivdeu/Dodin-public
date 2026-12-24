#!/usr/bin/env python3
"""Check a menu document (references/menu-format.md) for mechanical slips:
the kind that make the guest card, recipes and grocery list disagree.
It does not judge taste.

Usage:
  python validate.py menus/<slug>.md
  python validate.py -            (read the document from standard input)

Exit 0 when there are no errors (warnings allowed), 1 otherwise.
"""
from __future__ import annotations

import datetime
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from menu_doc import BULLET, STEP, WINE, Menu, read  # noqa: E402

STATUSES = ("idea", "planning", "ready", "served")
# Ingredients that only happen to carry a season in their name.
SEASON_IN_A_NAME = re.compile(r"\b(?:spring (?:onions?|greens?|rolls?|garlic|lamb|water)|(?:summer|winter) (?:squash|savou?ry|truffles?|purslane|melons?)|"
                              r"oignons? de printemps|truffes? d['’](?:été|automne|hiver))\b", re.I)
SEASON_WORDS = set("""spring summer autumn fall winter lente zomer herfst voorjaar najaar printemps été automne
hiver frühling sommer herbst primavera autunno inverno verano otoño invierno
january february march april may june july august september october november december
januari februari maart mei juni juli augustus oktober
janvier février mars avril juin juillet août septembre octobre novembre décembre""".split())
OCCASION_WORDS = set("""lunch dinner diner supper brunch menu borrel party feest feestje birthday verjaardag baby babies baby's
kerst christmas buffet etentje""".split())
# A course named only by its temperature says nothing about the food.
SERVING_WORDS = set("""cold cool chilled hot warm fresh crisp sweet savoury savory oven bites snacks
koud koude fris frisse warm warme heet hete lauw lauwe zoet zoete hartig hartige hapjes hapje
from the out of and then uit de het van en dan froid chaud frais sucré four du et kalt warm frisch süß ofen aus dem und""".split())
ONE_AFTER_ANOTHER = re.compile(r"\b(then|followed by|daarna|gevolgd door|vervolgens|puis|danach)\b", re.I)
NO_MOMENTS = re.compile(r"\b(moments?|momenten)\s*:", re.I)
# Why someone doesn't eat something. A menu needs what and how strictly, not a medical reason.
REASON = re.compile(r"(?<!\bno )(?<!\bgeen )(?<!\bwithout )(?<!\bzonder )\b(?:allerg(?:y|ies|ic|ie|ieën|isch|ique|isch\w*)|(?:\w+-?)?intoleran\w*|(?:\w+-?)?intolérant\w*|"
                    r"co?eliac\w*|coeliakie|zöliakie|anaphyla\w*|diabet\w*|pregnan\w*|zwanger\w*|enceinte|schwanger\w*)\b", re.I)
NO_REASON = "it says why someone doesn't eat something: write only what they don't eat and how strictly (also if not even traces), not the reason"
STOP = set("""g kg ml cl l tsp tbsp cup cups oz lb large small medium fresh unsalted salted cold cubed trimmed for or of
and the to finish a an about whole half removed roe dried dark light hand dived picked white yolk zest leaf juice
peeled sliced chopped finely extra water ice
kokend koud ijskoud lauw heet warm vers verse grote kleine fijn fijne grof tot van voor het een""".split())
# Dutch glues words together: what is done to an ingredient, or taken from it, is not another ingredient.
PART = re.compile(r"(?<=\w{4})(sap|rasp|schil)$")
EGG = {"eiwit", "eidoier", "eigel"}


def words(text: str) -> set[str]:
    return set(re.findall(r"[\wÀ-ÿ]+", text.lower()))


def key_words(text: str) -> set[str]:
    def singular(w: str) -> str:
        if w.endswith("ies") and len(w) > 4:
            return w[:-3] + "y"
        if w.endswith(("ches", "shes", "sses", "xes", "oes")) and len(w) > 4:
            return w[:-2]
        return w[:-1] if w.endswith("s") and not w.endswith("ss") and len(w) > 3 else w
    found = re.findall(r"[a-zà-ÿ]{3,}", re.sub(r"\(.*?\)", " ", text.lower()))
    return {stem(singular(w)) for w in found if w not in STOP and singular(w) not in STOP}


def stem(word: str) -> str:
    """One form for singular and plural, in Dutch too: walnoot and walnoten, citroensap and citroenen."""
    word = PART.sub("", word)
    while word.endswith("en") and len(word) > 5:
        word = word[:-2]
    word = re.sub(r"(.)\1", r"\1", word)
    word = word[:-1] + {"z": "s", "v": "f"}.get(word[-1], word[-1])
    return "eier" if word in EGG else word


def on_the_list(item: set[str], bag: set[str]) -> bool:
    """Also when one of the two is more precise: suiker and kristalsuiker."""
    return any(a == b or min(len(a), len(b)) >= 5 and (a.endswith(b) or b.endswith(a)) for a in item for b in bag)


def ingredients(lines: list[str]) -> list[str]:
    """The bullets of a recipe before its first numbered step."""
    out = []
    for line in lines:
        if STEP.match(line):
            break
        m = BULLET.match(line)
        if m:
            out.append(m.group(1))
    return out


def check(menu: Menu) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    meta, courses, moments = menu.meta, menu.of("course"), menu.of("moment")
    status = (meta.get("status") or "planning").lower()
    finished = status in ("ready", "served")

    if not menu.has_front_matter:
        errors.append("no front matter: start with a --- block (title, count, status)")
    if not menu.title:
        errors.append("the menu has no title")
    if status not in STATUSES:
        errors.append(f"status must be one of {', '.join(STATUSES)}, not '{status}'")
    if meta.get("date"):
        try:
            datetime.date.fromisoformat(meta["date"])
        except ValueError:
            errors.append(f"date should look like 2026-11-21, not '{meta['date']}'")
    number = re.search(r"\d+", meta.get("count", ""))
    count = int(number.group()) if number else None
    if courses and not count:
        warnings.append("no count in the front matter, so servings aren't checked")

    numbers = [c.number for c in courses]
    if numbers != list(range(1, len(courses) + 1)):
        errors.append(f"courses should be numbered 1 to {len(courses)} in order, got {numbers}")

    needed = []
    for s in courses + moments:
        if s.number is not None and not s.dishes:
            errors.append(f"course '{s.name}' names no dishes: write '## {s.number}. {s.name} — dishes'")
        recipes = [r for r in s.recipes() if r[0]]
        if finished and s.number is not None and not recipes:
            errors.append(f"course '{s.name}' has no recipe (### heading), but the menu is {status}")
        for title, lines in recipes:
            items = ingredients(lines)
            if not items:
                errors.append(f"recipe '{title}' has no ingredients (- lines before the steps)")
            if not any(STEP.match(x) for x in lines):
                errors.append(f"recipe '{title}' has no numbered steps")
            needed += [(i, title) for i in items]
            serves = re.search(r"\b(?:serves|voor|für|pour)\s+(\d+)\b", "\n".join(lines), re.I)
            if count and serves and int(serves.group(1)) != count:
                errors.append(f"recipe '{title}' serves {serves.group(1)}, the menu is for {count}")

    labels = [("the title", menu.title), ("the tagline", menu.tagline)]
    labels += [(f"'{s.name}'", f"{s.name} {s.dishes}") for s in courses + moments]
    for label, text in labels:
        hit = words(SEASON_IN_A_NAME.sub(" ", text)) & SEASON_WORDS
        if hit:
            errors.append(f"{label} names the season or month ({', '.join(sorted(hit))}): it's a constraint, not a theme")

    # What makes it a menu rather than a list: a name, an idea, a reason per course.
    if courses and (len(courses) > 1 or meta.get("guests") or finished and menu.of("timeline")):
        if not menu.tagline:
            (warnings if status == "served" else errors).append("no line under the title: write one '> ' sentence that says what kind of meal is waiting")
        if hit := words(menu.title) & OCCASION_WORDS:
            warnings.append(f"the title names the occasion ({', '.join(sorted(hit))}): give it a name that invites")
        for c in courses:
            if (named := words(c.name)) and named <= SERVING_WORDS:
                warnings.append(f"course '{c.name}' is named after how it is served: give it a name that tempts, in the voice of this menu")
        if ONE_AFTER_ANOTHER.search(re.split(r"[;·]", courses[0].wine or "")[0]):
            warnings.append(f"course '{courses[0].name}' pours two drinks one after the other: if the first is for the arrival, give it its own '## ' section")
        if status == "ready" and not moments and not NO_MOMENTS.search(" ".join(s.text for s in menu.of("reserved"))):
            warnings.append("no moments around the meal, such as something on arrival or at the end: propose one or two, or write '- Moments: none, <why>' in Notes")
        for c in courses if status != "idea" else []:
            before = c.recipes()[0] if c.recipes() else ("", [])
            prose = [x for x in before[1] if x.strip() and not WINE.match(x) and not BULLET.match(x) and not STEP.match(x)]
            if before[0] or not prose:
                warnings.append(f"course '{c.name}' has no line under its heading that makes you look forward to it")
        if status != "idea" and not any(s.name.lower() == "about" for s in menu.sections):
            warnings.append("no '## About': the story of the menu")

    if REASON.search("\n".join([" ".join(meta.values()), *(f"{s.name} {s.text}" for s in menu.sections)])):
        warnings.append(NO_REASON)

    if any(c.wine for c in courses):
        warnings += [f"course '{c.name}' has no Wine: or Drink: line, others do" for c in courses if not c.wine]

    timeline = menu.of("timeline")
    if timeline:
        text = key_words(" ".join(s.text for s in timeline))
        for m in moments:
            if not key_words(f"{m.name} {m.dishes}") & text:
                warnings.append(f"the timeline never mentions '{m.name}'")
    groceries = [b for s in menu.of("groceries") for b in s.bullets()]
    if groceries:
        bag = set().union(*map(key_words, groceries))
        made = [(title, key_words(title)) for title in {t for _, t in needed}]
        for item, title in needed:
            keys = key_words(item)
            homemade = any(t != title and words_ and words_ <= keys for t, words_ in made)
            if keys and not homemade and not on_the_list(keys, bag):
                errors.append(f"groceries are missing: {item} ({title})")
        heads = [" ".join(sorted(key_words(g))) for g in groceries]
        for h in sorted({h for h in heads if h and heads.count(h) > 1}):
            warnings.append(f"groceries list '{h}' more than once: merge it")
        if any("- [" not in x for s in menu.of("groceries") for x in s.lines if BULLET.match(x)):
            warnings.append("write groceries as '- [ ] item'")
    # One course and no guests: a recipe someone wanted to keep.
    one_recipe = len(courses) == 1 and not moments and not meta.get("guests")
    if finished and not one_recipe:
        warnings += [f"the menu is {status} but has no {name}"
                     for name, there in (("Timeline", timeline), ("Groceries", groceries)) if not there]
    return errors, warnings


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(sys.argv) == 2 else 1
    try:
        menu = read(sys.argv[1])
    except OSError as exc:
        print(f"can't read the menu: {exc}", file=sys.stderr)
        return 1
    errors, warnings = check(menu)
    for w in warnings:
        print(f"WARN    {w}")
    for e in errors:
        print(f"ERROR   {e}")
    card = [f"{s.name}" for s in menu.sections if s.kind in ("course", "moment")]
    print("On the guest card, in order: " + (", ".join(card) or "nothing yet"))
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
