#!/usr/bin/env python3
"""Fallback guest card: a menu document → one printable HTML page in the house
style. For environments without artifacts and without the Dodin connector (whose
menu page has the card). The rest of the menu reads fine as markdown.

Usage:
  python render.py menus/<slug>.md [-o guest-menu.html] [--title] [--no-moments] [--no-wine]
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from menu_doc import read  # noqa: E402

CSS = """
@page { size: A4; margin: 0; }
html, body { margin: 0; padding: 0; }
body { min-height: 297mm; display: flex; justify-content: center; align-items: center;
       font-family: 'Cormorant Garamond', Georgia, serif; color: #1A1410; background: #fff; }
.menu { text-align: center; padding: 0 48px; max-width: 420px; width: 100%; }
h1 { font-size: 26px; font-weight: 600; margin: 0 0 28px; line-height: 1.3; }
.course { margin-bottom: 16px; }
h2 { font-size: 18px; font-weight: 600; margin: 0; }
p { font-size: 16px; margin: 2px 0 0; }
.wine { font-size: 13px; color: #6B6560; margin: 4px 0 0; font-style: italic; }
.moment { margin-bottom: 16px; font-size: 14px; color: #6B6560; }
"""
PRICE = re.compile(r"(?:,\s*|\s+)?(?:[€$£]\s?\d+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?\s?(?:€|eur|euro|usd|gbp)\b)", re.I)


def card_wine(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = PRICE.sub("", re.sub(r"[*_`]", "", text))
    return re.sub(r"\(\s*[,;]?\s*\)", "", text).strip(" ,;")


def guest_card(menu, title: bool, moments: bool, wine: bool) -> str:
    e = html.escape
    out = [f"<h1>{e(menu.title)}</h1>"] if title else []
    for s in menu.of("course", "moment"):
        pour = f'<p class="wine">{e(card_wine(s.wine))}</p>' if wine and s.wine else ""
        if s.number is not None:
            out.append(f'<div class="course"><h2>{e(s.name)}</h2><p>{e(s.dishes)}</p>{pour}</div>')
        elif moments:
            out.append(f'<div class="moment">{e(s.dishes or s.name)}{pour}</div>')
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{e(menu.title)}</title><style>{CSS}</style>'
            f'</head><body><main class="menu">{"".join(out)}</main></body></html>\n')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("menu")
    ap.add_argument("-o", "--out", default="guest-menu.html")
    ap.add_argument("--title", action="store_true", help="print the menu's title on the card")
    ap.add_argument("--no-moments", action="store_true")
    ap.add_argument("--no-wine", action="store_true")
    a = ap.parse_args()
    menu = read(a.menu)
    if not menu.of("course"):
        print("the menu has no courses yet", file=sys.stderr)
        return 1
    Path(a.out).write_text(guest_card(menu, a.title, not a.no_moments, not a.no_wine), encoding="utf-8")
    print(a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
