#!/usr/bin/env python3
"""Check (and optionally tidy) a menu record: menus/<slug>/menu.json.

Catches the mechanical slips that make deliverables disagree with each other.
It does not judge taste. Shape: references/schema.md.

Usage:
  python validate.py menus/<slug> [--fix] [--json]

--fix: add course/moment keys (c1…, m1…), resolve wine `for` names to keys,
       tidy quantities, drop cheaper/splurge bottles whose price contradicts
       their role. Writes the file back.
Exit 0 when there are no errors (warnings allowed), 1 otherwise.

Ported in spirit from backend/agent/tools.py (_assign_keys, _resolve_course_key,
_normalize_course_refs) and services/claude.py (_validate_price_ordering).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quantities import prettify_grocery_item, prettify_instruction, prettify_quantity  # noqa: E402

WHEN = {"before_meal", "with_courses", "between_courses", "after_meal"}
ROLES = {"main", "cheaper", "splurge", "detour"}
SEASON_WORDS = {
    "spring", "summer", "autumn", "fall", "winter",
    "lente", "zomer", "herfst", "voorjaar", "najaar",
    "printemps", "été", "automne", "hiver",
    "frühling", "sommer", "herbst",
    "primavera", "autunno", "inverno", "verano", "otoño", "invierno",
}
MONTHS = {
    "january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december",
    "januari", "februari", "maart", "mei", "juni", "juli", "augustus", "oktober",
    "janvier", "février", "mars", "avril", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre",
}
SPIRITS = re.compile(r"cognac|armagnac|whisk|calvados|amaro|grappa|negroni|cocktail|\bgin\b|\brum\b|vodka|mezcal|tequila|eau[- ]de[- ]vie|jenever", re.I)
WINE_WORDS = re.compile(r"wine|wijn|\bvin\b|vino|wein|champagne|cr[ée]mant|cava|prosecco|sherry|fino|manzanilla|port\b|madeira|marsala|sauternes|tokaj|riesling|moscato", re.I)


class Report:
    def __init__(self) -> None:
        self.errors, self.warnings, self.fixes = [], [], []


def parse_price(price) -> float | None:
    if price is None:
        return None
    if isinstance(price, (int, float)):
        return float(price)
    nums = re.findall(r"\d+(?:[.,]\d+)?", str(price))
    return float(nums[0].replace(",", ".")) if nums else None


def words(text: str) -> set[str]:
    return set(re.findall(r"[\wÀ-ÿ]+", (text or "").lower()))


def key_words(s: str) -> set[str]:
    s = re.sub(r"\(.*?\)", " ", s.lower())
    stop = {"g", "kg", "ml", "cl", "l", "tsp", "tbsp", "cup", "cups", "oz", "lb", "large", "small", "medium", "fresh",
            "unsalted", "salted", "cold", "cubed", "trimmed", "for", "or", "of", "and", "the", "to", "finish", "a", "an",
            "about", "whole", "half", "removed", "roe", "dried", "dark", "light", "hand", "dived", "picked",
            "white", "yolk", "zest", "leaf", "juice", "peeled", "sliced", "chopped", "finely", "extra"}

    def singular(w: str) -> str:
        if w.endswith("ies") and len(w) > 4:
            return w[:-3] + "y"
        if w.endswith(("ches", "shes", "sses", "xes", "oes")) and len(w) > 4:
            return w[:-2]
        if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
            return w[:-1]
        return w
    return {singular(w) for w in re.findall(r"[a-zà-ÿ]{3,}", s) if singular(w) not in stop and w not in stop}


def assign_keys(menu: dict, rep: Report) -> None:
    def next_idx(items, prefix):
        return max((int(i["key"][1:]) for i in items if str(i.get("key", "")).startswith(prefix) and i["key"][1:].isdigit()), default=0)
    courses, moments = menu.get("courses", []), menu.get("moments", [])
    ci, mi = next_idx(courses, "c"), next_idx(moments, "m")
    for c in sorted(courses, key=lambda c: c.get("position", 0)):
        if not c.get("key"):
            ci += 1
            c["key"] = f"c{ci}"
            rep.fixes.append(f"key {c['key']} → course '{c.get('name')}'")
    for m in moments:
        if not m.get("key"):
            mi += 1
            m["key"] = f"m{mi}"
            rep.fixes.append(f"key {m['key']} → moment '{m.get('name')}'")


def resolve_key(value: str, menu: dict) -> str:
    items = list(menu.get("courses", [])) + list(menu.get("moments", []))
    v = (value or "").strip().lower()
    for it in items:
        if it.get("key") and v in (it["key"].lower(), str(it.get("name", "")).lower()):
            return it["key"]
    for it in items:
        n = str(it.get("name", "")).lower()
        if it.get("key") and n and (v.startswith(n) or n.startswith(v)):
            return it["key"]
    return value


def check(menu: dict, rep: Report, fix: bool) -> None:
    ctx = menu.get("context") or {}
    guests = ctx.get("guest_count")
    if not ctx:
        rep.warnings.append("no context block — guest count and language checks skipped")
    elif not guests:
        rep.warnings.append("context.guest_count missing")

    courses = menu.get("courses") or []
    recipes = menu.get("recipes") or []
    moments = menu.get("moments") or []
    if not courses:
        return  # still in ideation/design: nothing more to check

    if fix:
        assign_keys(menu, rep)
    elif any(not i.get("key") for i in courses + moments):
        rep.warnings.append("courses/moments without key — run with --fix")

    keys = [i.get("key") for i in courses + moments if i.get("key")]
    for k in {k for k in keys if keys.count(k) > 1}:
        rep.errors.append(f"duplicate key {k}")

    pos = sorted(c.get("position", 0) for c in courses)
    if pos != list(range(1, len(courses) + 1)):
        rep.errors.append(f"course positions should run 1..{len(courses)}, got {pos}")

    titles = {r.get("title") for r in recipes}
    used = set()
    for c in courses:
        if not c.get("dishes"):
            rep.errors.append(f"course '{c.get('name')}' has no dishes")
        for d in c.get("dishes", []):
            t = d.get("recipe")
            used.add(t)
            if recipes and t not in titles:
                rep.errors.append(f"course '{c.get('name')}': dish '{t}' has no recipe with that exact title")
    for m in moments:
        if m.get("recipe"):
            used.add(m["recipe"])
            if m["recipe"] not in titles:
                rep.errors.append(f"moment '{m.get('name')}': recipe '{m['recipe']}' not found in recipes")
    for t in titles - used:
        rep.warnings.append(f"recipe '{t}' is not used by any course or moment")

    for r in recipes:
        n = r.get("title", "?")
        for f in ("ingredients", "steps"):
            if not r.get(f):
                rep.errors.append(f"recipe '{n}' has no {f}")
        if guests and r.get("servings") not in (None, guests):
            rep.errors.append(f"recipe '{n}' serves {r.get('servings')}, guest_count is {guests}")
        for ing in r.get("ingredients", []):
            if not str(ing.get("item", "")).strip():
                rep.errors.append(f"recipe '{n}' has an ingredient without a name")
            if fix and ing.get("quantity"):
                ing["quantity"] = prettify_quantity(str(ing["quantity"]))
        src = r.get("source")
        if src and not str(src.get("url", "")).startswith("http"):
            rep.warnings.append(f"recipe '{n}' cites a source without a URL")

    banned = SEASON_WORDS | MONTHS
    for label, text in [("title", menu.get("title")), ("idea", menu.get("idea"))] + \
            [(f"recipe '{r.get('title')}'", f"{r.get('title', '')} {r.get('description', '')}") for r in recipes] + \
            [(f"course '{c.get('name')}'", c.get("name")) for c in courses]:
        hit = words(text or "") & banned
        if hit:
            rep.errors.append(f"{label} mentions the season/month ({', '.join(sorted(hit))}) — season is a constraint, not a theme")

    n = len(courses)
    for m in moments:
        nm = m.get("name", "?")
        if m.get("when") not in WHEN:
            rep.errors.append(f"moment '{nm}': when must be one of {sorted(WHEN)}")
        mt = re.search(r"(after|before)\s+course\s+(\d+)", m.get("position") or "", re.I)
        if mt and not 1 <= int(mt.group(2)) <= n:
            rep.errors.append(f"moment '{nm}' is placed relative to a course that doesn't exist")
        if m.get("is_wine") and SPIRITS.search(nm) and not WINE_WORDS.search(nm):
            rep.errors.append(f"moment '{nm}' is a spirit/cocktail but is marked is_wine")

    check_wine(menu, rep, fix)
    check_host_pack(menu, rep, fix)


def check_wine(menu: dict, rep: Report, fix: bool) -> None:
    wine = menu.get("wine")
    if not wine:
        return
    courses, moments = menu.get("courses", []), menu.get("moments", [])
    wine_keys = [c.get("key") for c in courses] + [m.get("key") for m in moments if m.get("is_wine")]
    pairings = wine.get("pairings") or []

    if fix:
        for p in pairings:
            k = resolve_key(str(p.get("for", "")), menu)
            if k != p.get("for"):
                rep.fixes.append(f"wine for '{p.get('for')}' → {k}")
                p["for"] = k

    seen = [p.get("for") for p in pairings]
    for k in {k for k in seen if seen.count(k) > 1}:
        rep.errors.append(f"more than one wine pairing for {k}")
    for p in pairings:
        k = p.get("for")
        if k not in wine_keys:
            spirit = next((m for m in moments if m.get("key") == k and not m.get("is_wine")), None)
            rep.errors.append(f"wine pairing for '{k}': " + ("that moment is not wine" if spirit else "no such course or wine moment"))
        kinds = [x for x in ("style", "bottles", "own_bottle") if p.get(x)]
        if not kinds:
            rep.errors.append(f"wine pairing for {k} has no style, bottles or own_bottle")
        if p.get("own_bottle") and p.get("bottles"):
            rep.errors.append(f"wine for {k}: the user's own bottle is set, shop bottles must not replace it")
        if p.get("style") and not p.get("bottles") and not p.get("own_bottle"):
            ex = p.get("examples") or []
            if not 1 <= len(ex) <= 4:
                rep.warnings.append(f"wine style for {k}: give 2–3 example grapes/regions")
        bottles = p.get("bottles") or []
        if bottles:
            roles = [b.get("role", "main") for b in bottles]
            if roles.count("main") != 1:
                rep.errors.append(f"wine for {k}: needs exactly one main bottle (has {roles.count('main')})")
            for b in bottles:
                if b.get("role", "main") not in ROLES:
                    rep.errors.append(f"wine for {k}: unknown role '{b.get('role')}'")
                if not (b.get("clean_name") or b.get("name")):
                    rep.errors.append(f"wine for {k}: a bottle without a name")
                if not str(b.get("url", "")).startswith("http"):
                    rep.warnings.append(f"wine for {k}: '{b.get('clean_name') or b.get('name')}' has no product URL")
                if b.get("price") is None:
                    rep.warnings.append(f"wine for {k}: '{b.get('clean_name') or b.get('name')}' has no price")
                if re.search(r"\||\s-\s(witte|rode|ros[ée]) wijn|- (white|red) wine|vino (rosso|bianco)", b.get("clean_name") or ""):
                    rep.warnings.append(f"wine for {k}: clean_name still has shop noise: {b.get('clean_name')}")
            main = next((b for b in bottles if b.get("role", "main") == "main"), None)
            mp = parse_price(main.get("price")) if main else None
            keep = []
            for b in bottles:
                bp, role, bad = parse_price(b.get("price")), b.get("role"), None
                if mp is not None and bp is not None:
                    if role == "cheaper" and bp >= mp:
                        bad = f"'cheaper' bottle costs {bp}, main costs {mp}"
                    if role == "splurge" and bp <= mp:
                        bad = f"'splurge' bottle costs {bp}, main costs {mp}"
                if bad:
                    if fix:
                        rep.fixes.append(f"wine for {k}: dropped — {bad}")
                        continue
                    rep.errors.append(f"wine for {k}: {bad}")
                keep.append(b)
            if fix:
                p["bottles"] = keep
            names = [str(b.get("clean_name") or b.get("name")).lower() for b in bottles]
            if len(set(names)) != len(names):
                rep.errors.append(f"wine for {k}: the same bottle twice")

    if pairings:
        covered = set(seen)
        for k in wine_keys:
            if k not in covered:
                rep.warnings.append(f"no wine for {k}")
        if not wine.get("thesis"):
            rep.warnings.append("wine has no thesis")


def check_host_pack(menu: dict, rep: Report, fix: bool) -> None:
    tl = menu.get("timeline")
    if tl:
        blocks = tl.get("blocks") or []
        if len(blocks) < 2:
            rep.errors.append("timeline should have several time blocks")
        for b in blocks:
            if not b.get("when") or not b.get("tasks"):
                rep.errors.append(f"timeline block '{b.get('when')}' needs when and tasks")
            if fix:
                b["tasks"] = [prettify_instruction(t) for t in b.get("tasks", [])]
        text = " ".join(t for b in blocks for t in b.get("tasks", [])).lower()
        for m in menu.get("moments", []):
            if not key_words(m.get("name", "")) & key_words(text):
                rep.warnings.append(f"timeline never mentions moment '{m.get('name')}'")

    g = menu.get("grocery")
    if g:
        if fix:
            for cat in g:
                g[cat] = [prettify_grocery_item(i) for i in g[cat]]
        all_items = [i for cat in g.values() for i in cat]
        heads = [" ".join(sorted(key_words(i))) for i in all_items]
        for h in {h for h in heads if h and heads.count(h) > 1}:
            rep.warnings.append(f"grocery list has '{h}' more than once — merge it")
        bag = set().union(*(key_words(i) for i in all_items)) if all_items else set()
        missing = []
        for r in menu.get("recipes", []):
            for ing in r.get("ingredients", []):
                kw = key_words(ing.get("item", ""))
                if kw and not kw & bag:
                    missing.append(f"{ing.get('item')} ({r.get('title')})")
        for m in missing:
            rep.errors.append(f"grocery list is missing: {m}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    path = Path(a.folder) / "menu.json" if Path(a.folder).is_dir() else Path(a.folder)
    if not path.exists():
        print(f"no menu.json at {path}", file=sys.stderr)
        return 1
    menu = json.loads(path.read_text(encoding="utf-8"))
    rep = Report()
    check(menu, rep, a.fix)
    if a.fix:
        path.write_text(json.dumps(menu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if a.json:
        print(json.dumps({"errors": rep.errors, "warnings": rep.warnings, "fixes": rep.fixes}, ensure_ascii=False, indent=2))
    else:
        for x in rep.fixes:
            print(f"FIXED   {x}")
        for x in rep.warnings:
            print(f"WARN    {x}")
        for x in rep.errors:
            print(f"ERROR   {x}")
        print(f"\n{len(rep.errors)} error(s), {len(rep.warnings)} warning(s), {len(rep.fixes)} fix(es)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
