#!/usr/bin/env python3
"""Fallback renderer: menu.json → plain deliverables, for environments without
artifacts (or as a starting point for one).

Writes next to menu.json:
  guest-menu.html   printable A4 card in the house style
  recipes.md        every recipe in course order, chef's notes, attribution
  host-pack.md      description, timeline and grocery list (tick-boxes)
  wine.md           thesis and pairings (if any)

Guest-menu layout ported from backend/services/guest_menu_payload.py
(distribute_moments, wine text resolution) and guest_menu_pdf.py (CSS).

Usage:
  python render.py menus/<slug> [--show-title] [--show-moments] [--no-wine] [--pdf]
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

CSS = """
@page { size: A4; margin: 0; }
html, body { margin: 0; padding: 0; }
body { min-height: 297mm; display: flex; justify-content: center; align-items: center;
       font-family: 'Cormorant Garamond', Georgia, serif; color: #1A1410; background: #fff; }
.menu { text-align: center; padding: 0 48px; max-width: 420px; width: 100%; }
.title { font-size: 26px; font-weight: 600; margin: 0 0 28px; line-height: 1.3; }
.course { margin-bottom: 16px; }
.course-name { font-size: 18px; font-weight: 600; margin: 0; }
.course-desc { font-size: 16px; margin: 2px 0 0; }
.wine { font-size: 13px; color: #6B6560; margin: 4px 0 0; font-style: italic; }
.moment { margin-bottom: 12px; }
.moment-name { font-size: 14px; color: #6B6560; margin: 0; }
@media print { body { min-height: auto; } }
"""


def place_moments(moments, courses):
    before, after, unplaced, after_course = [], [], [], {}
    for m in moments:
        if m.get("when") == "before_meal":
            before.append(m)
            continue
        if m.get("when") == "after_meal":
            after.append(m)
            continue
        pos, idx = m.get("position") or "", -1
        a = re.search(r"after\s+course\s+(\d+)", pos, re.I)
        b = re.search(r"before\s+course\s+(\d+)", pos, re.I)
        if a:
            idx = int(a.group(1)) - 1
        elif b:
            idx = int(b.group(1)) - 2
        elif pos:
            idx = next((i for i, c in enumerate(courses) if c.get("name") == pos), -1)
        elif courses:
            idx = 0
        if 0 <= idx < len(courses):
            after_course.setdefault(idx, []).append(m)
        else:
            unplaced.append(m)
    return before, after_course, unplaced, after


def wine_line(key, menu):
    for p in (menu.get("wine") or {}).get("pairings", []):
        if p.get("for") != key:
            continue
        if p.get("own_bottle"):
            return p["own_bottle"].get("name")
        main = next((b for b in p.get("bottles") or [] if b.get("role", "main") == "main"), None)
        if main:
            return main.get("clean_name") or main.get("name")
        ex = " or ".join((p.get("examples") or [])[:2])
        return f"{ex} — {p.get('style')}" if ex and p.get("style") else (ex or p.get("style"))
    return None


def guest_menu(menu, show_title, show_moments, show_wine):
    e = html.escape
    courses = sorted(menu.get("courses", []), key=lambda c: c.get("position", 0))
    moments = [m for m in menu.get("moments", []) if m.get("guest_visible", True)] if show_moments else []
    before, mid, unplaced, after = place_moments(moments, courses)

    def moment_html(m):
        w = wine_line(m.get("key"), menu) if show_wine else None
        return f'<div class="moment"><p class="moment-name">{e(m.get("name", ""))}</p>' + \
               (f'<p class="wine">{e(w)}</p>' if w else "") + "</div>"

    body = [f'<h1 class="title">{e(menu.get("title", ""))}</h1>'] if show_title else []
    body += [moment_html(m) for m in before]
    for i, c in enumerate(courses):
        dishes = ", ".join(d.get("recipe", "") for d in c.get("dishes", []))
        w = wine_line(c.get("key"), menu) if show_wine else None
        body.append(f'<div class="course"><p class="course-name">{e(c.get("name", ""))}</p>'
                    f'<p class="course-desc">{e(dishes)}</p>' + (f'<p class="wine">{e(w)}</p>' if w else "") + "</div>")
        body += [moment_html(m) for m in mid.get(i, [])]
    body += [moment_html(m) for m in unplaced + after]
    lang = (menu.get("context") or {}).get("language", "en")
    return (f'<!DOCTYPE html>\n<html lang="{e(lang)}">\n<head>\n<meta charset="utf-8">\n'
            f'<title>{e(menu.get("title", "Menu"))}</title>\n<style>{CSS}</style>\n</head>\n'
            '<body>\n<div class="menu">\n' + "\n".join(body) + "\n</div>\n</body>\n</html>\n")


def ing(i):
    q = " ".join(x for x in (str(i.get("quantity", "")).strip(), str(i.get("unit", "")).strip()) if x)
    return f"- {q} {i.get('item', '')}".replace("-  ", "- ")


def recipe_md(r, h="##"):
    out = [f"{h} {r.get('title', '')}", "", r.get("description", ""), ""]
    meta = " · ".join(f"{k.replace('_', ' ')}: {r[k]}" for k in ("prep_time", "cook_time", "servings") if r.get(k))
    if meta:
        out += [f"*{meta}*", ""]
    out += ["**Ingredients**", ""] + [ing(i) for i in r.get("ingredients", [])] + [""]
    out += ["**Method**", ""] + [f"{n}. {s}" for n, s in enumerate(r.get("steps", []), 1)] + [""]
    if r.get("chef_notes"):
        out += ["**Chef's notes**", ""] + [f"- {x}" for x in r["chef_notes"]] + [""]
    if r.get("make_ahead"):
        out += [f"**Make ahead:** {r['make_ahead']}", ""]
    s = r.get("source")
    if s and s.get("url"):
        out += [f"*Adapted from [{s.get('title') or s['url']}]({s['url']})*", ""]
    return out


def recipes_md(menu):
    by = {r.get("title"): r for r in menu.get("recipes", [])}
    out = [f"# {menu.get('title', '')}", "", f"> {menu.get('idea', '')}", ""]
    done = set()
    for c in sorted(menu.get("courses", []), key=lambda c: c.get("position", 0)):
        out += [f"# {c.get('position')}. {c.get('name')}", "", f"*{c.get('why', '')}*", ""]
        for d in c.get("dishes", []):
            r = by.get(d.get("recipe"))
            out += recipe_md(r) if r else [f"## {d.get('recipe')} — recipe missing", ""]
            done.add(d.get("recipe"))
    extra = [m for m in menu.get("moments", [])]
    if extra:
        out += ["# Finishing touches", ""]
        for m in extra:
            out += [f"## {m.get('name')}", "", m.get("why", ""), ""]
            if m.get("serve"):
                out += [m["serve"], ""]
            if m.get("recipe") and m["recipe"] in by and m["recipe"] not in done:
                out += recipe_md(by[m["recipe"]], "###")
    return "\n".join(out).rstrip() + "\n"


def host_pack_md(menu):
    out = [f"# Host pack — {menu.get('title', '')}", ""]
    if menu.get("description"):
        out += [menu["description"], ""]
    tl = menu.get("timeline")
    if tl:
        out += ["## Timeline", "", tl.get("summary", ""), ""]
        for b in tl.get("blocks", []):
            out += [f"### {b.get('when')}", ""] + [f"- [ ] {t}" for t in b.get("tasks", [])] + [""]
    g = menu.get("grocery")
    if g:
        out += ["## Grocery list", ""]
        for cat, items in g.items():
            if items:
                out += [f"### {cat}", ""] + [f"- [ ] {i}" for i in items] + [""]
    return "\n".join(out).rstrip() + "\n"


def wine_md(menu):
    w = menu.get("wine")
    if not w or not w.get("pairings"):
        return None
    names = {c.get("key"): c.get("name") for c in menu.get("courses", [])}
    names.update({m.get("key"): m.get("name") for m in menu.get("moments", [])})
    out = [f"# Wine — {menu.get('title', '')}", ""]
    if w.get("thesis"):
        out += [f"> {w['thesis']}", ""]
    if (w.get("shop") or {}).get("browsed"):
        out += [f"*{w['shop'].get('name', 'Shop')}: looked at {w['shop']['browsed']}*", ""]
    for p in w["pairings"]:
        out += [f"## {names.get(p.get('for'), p.get('for'))}", ""]
        if p.get("own_bottle"):
            ob = p["own_bottle"]
            out += [f"**Your bottle:** {ob.get('name')}" + (f" — {ob['note']}" if ob.get("note") else ""), ""]
        elif p.get("bottles"):
            for b in p["bottles"]:
                link = f" — [{b.get('price', '')}]({b['url']})" if b.get("url") else (f" — {b['price']}" if b.get("price") else "")
                out += [f"- **{b.get('role', 'main')}:** {b.get('clean_name') or b.get('name')}{link}  ", f"  {b.get('why', '')}"]
            out.append("")
        if p.get("style"):
            out += [f"**{p['style']}** — {', '.join(p.get('examples') or [])}", "", p.get("why", ""), ""]
    return "\n".join(out).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--show-title", action="store_true")
    ap.add_argument("--show-moments", action="store_true")
    ap.add_argument("--no-wine", action="store_true")
    ap.add_argument("--pdf", action="store_true", help="also write guest-menu.pdf (needs weasyprint)")
    a = ap.parse_args()
    base = Path(a.folder)
    p = base / "menu.json"
    if not p.exists():
        print(f"no menu.json in {base}", file=sys.stderr)
        return 1
    menu = json.loads(p.read_text(encoding="utf-8"))
    if not menu.get("courses"):
        print("menu has no courses yet — nothing to render", file=sys.stderr)
        return 1
    written = []
    page = guest_menu(menu, a.show_title, a.show_moments, not a.no_wine)
    (base / "guest-menu.html").write_text(page, encoding="utf-8")
    written.append("guest-menu.html")
    (base / "recipes.md").write_text(recipes_md(menu), encoding="utf-8")
    written.append("recipes.md")
    if menu.get("timeline") or menu.get("grocery") or menu.get("description"):
        (base / "host-pack.md").write_text(host_pack_md(menu), encoding="utf-8")
        written.append("host-pack.md")
    w = wine_md(menu)
    if w:
        (base / "wine.md").write_text(w, encoding="utf-8")
        written.append("wine.md")
    if a.pdf:
        try:
            from weasyprint import HTML  # type: ignore
            HTML(string=page).write_pdf(str(base / "guest-menu.pdf"))
            written.append("guest-menu.pdf")
        except ImportError:
            print("WeasyPrint not installed — print guest-menu.html from a browser instead.", file=sys.stderr)
    print("wrote " + ", ".join(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
