#!/usr/bin/env python3
"""Fetch recipe pages and extract their schema.org Recipe JSON-LD.

Stands in for the app's Firecrawl /scrape + LLM extract (services/firecrawl.py).
Most recipe sites embed a schema.org Recipe for search engines; this reads it
with the standard library only. When a page has none, the script says so and
you extract the recipe yourself with a web-fetch tool, writing the same shape.

Usage:
  python fetch_recipe.py URL [URL ...] --out menus/<slug>/sources/
  python fetch_recipe.py --html saved_page.html --url https://... --out DIR   (offline)

Output: one JSON file per recipe:
  {title, description, ingredients:[{item, quantity, unit}], instructions:[...],
   prep_time, cook_time, servings, image_url, techniques:[], cuisine, url}
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import html as html_lib
import json
import re
import sys
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (compatible; recipe-fetch/1.0)"
LD_RE = re.compile(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)
UNITS = ("g", "kg", "mg", "ml", "cl", "dl", "l", "tsp", "tbsp", "teaspoons?", "tablespoons?", "cups?",
         "oz", "ounces?", "lbs?", "pounds?", "pinch(?:es)?", "cloves?", "bunch(?:es)?", "sprigs?",
         "el", "tl", "stuks?", "takjes?", "teentjes?", "cs", "cc", "c\\.à\\.s\\.", "c\\.à\\.c\\.")
QTY_RE = re.compile(r"^\s*((?:\d+\s+)?\d+(?:[.,/]\d+)?|[½¼¾⅓⅔⅛])\s*(" + "|".join(UNITS) + r")?\.?\s+(.*)$", re.I)


def fetch(url: str, timeout: float = 20.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en,*;q=0.5"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        charset = r.headers.get_content_charset() or "utf-8"
        return r.read().decode(charset, errors="replace")


def iter_nodes(data):
    if isinstance(data, list):
        for d in data:
            yield from iter_nodes(d)
    elif isinstance(data, dict):
        yield data
        for k in ("@graph", "mainEntity", "itemListElement"):
            if k in data:
                yield from iter_nodes(data[k])


def is_recipe(node: dict) -> bool:
    t = node.get("@type")
    return t == "Recipe" or (isinstance(t, list) and "Recipe" in t)


def text(v) -> str:
    if v is None:
        return ""
    if isinstance(v, list):
        v = v[0] if v else ""
    if isinstance(v, dict):
        v = v.get("text") or v.get("name") or v.get("url") or ""
    return html_lib.unescape(re.sub(r"<[^>]+>", "", str(v))).strip()


def iso_duration(v) -> str | None:
    s = text(v)
    m = re.fullmatch(r"P(?:T)?(?:(\d+)H)?(?:(\d+)M)?", s.replace("PT0H", "PT"))
    if not m or not any(m.groups()):
        return s or None
    h, mi = int(m.group(1) or 0), int(m.group(2) or 0)
    return " ".join(p for p in (f"{h} h" if h else "", f"{mi} min" if mi else "") if p)


def instructions(v) -> list[str]:
    out: list[str] = []
    if isinstance(v, str):
        return [s.strip() for s in re.split(r"\n+|(?<=\.)\s{2,}", html_lib.unescape(re.sub(r"<[^>]+>", "\n", v))) if s.strip()]
    for item in v or []:
        if isinstance(item, str):
            out.append(text(item))
        elif isinstance(item, dict):
            if item.get("@type") == "HowToSection":
                out += instructions(item.get("itemListElement"))
            else:
                out.append(text(item.get("text") or item.get("name")))
    return [s for s in out if s]


def ingredient(s: str) -> dict:
    s = text(s)
    m = QTY_RE.match(s)
    if m:
        return {"item": m.group(3).strip(), "quantity": m.group(1).strip(), "unit": (m.group(2) or "").strip()}
    return {"item": s, "quantity": "", "unit": ""}


def servings(v) -> int | None:
    m = re.search(r"\d+", text(v))
    return int(m.group()) if m else None


def extract(page: str, url: str) -> dict | None:
    for block in LD_RE.findall(page):
        try:
            data = json.loads(block.strip())
        except json.JSONDecodeError:
            try:
                data = json.loads(re.sub(r"[\x00-\x1f]", " ", block.strip()))
            except json.JSONDecodeError:
                continue
        for node in iter_nodes(data):
            if is_recipe(node):
                img = node.get("image")
                if isinstance(img, list):
                    img = img[0] if img else None
                if isinstance(img, dict):
                    img = img.get("url")
                return {
                    "title": text(node.get("name")),
                    "description": text(node.get("description")),
                    "ingredients": [ingredient(i) for i in node.get("recipeIngredient") or []],
                    "instructions": instructions(node.get("recipeInstructions")),
                    "prep_time": iso_duration(node.get("prepTime")),
                    "cook_time": iso_duration(node.get("cookTime")),
                    "servings": servings(node.get("recipeYield")),
                    "image_url": img,
                    "techniques": [t for t in re.split(r",\s*", text(node.get("cookingMethod"))) if t],
                    "cuisine": text(node.get("recipeCuisine")) or None,
                    "url": url,
                }
    return None


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "recipe"


def handle(url: str, page: str | None, out: Path) -> tuple[str, str]:
    try:
        page = page if page is not None else fetch(url)
    except Exception as e:  # network blocked, 403, timeout…
        return url, f"FAILED fetch ({e.__class__.__name__}: {e}) — use a web-fetch tool and extract manually"
    r = extract(page, url)
    if not r or not r["ingredients"]:
        return url, "NO JSON-LD RECIPE — extract manually from the page (or try the fallback URL)"
    path = out / f"{slugify(r['title'] or url)}.json"
    path.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return url, f"OK {path} ({len(r['ingredients'])} ingredients, {len(r['instructions'])} steps)"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--html", help="parse a saved HTML file instead of fetching")
    ap.add_argument("--url", help="source URL for --html")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    if args.html:
        u, msg = handle(args.url or args.html, Path(args.html).read_text(encoding="utf-8", errors="replace"), out)
        print(f"{u}: {msg}")
        return 0 if msg.startswith("OK") else 1
    if not args.urls:
        ap.error("give at least one URL or --html")
    ok = True
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        for u, msg in ex.map(lambda u: handle(u, None, out), args.urls):
            print(f"{u}: {msg}")
            ok &= msg.startswith("OK")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
