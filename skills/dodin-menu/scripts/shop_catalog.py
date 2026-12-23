#!/usr/bin/env python3
"""Build and query the catalog of a drinks shop: wine, beer, cider, spirits, alcohol-free.

Stands in for the app's crawl pipeline (services/wine_shop.py run_crawl_pipeline:
Firecrawl /map -> meta-tag scrape -> Haiku wine filter -> DB) and the Haiku
shortlist flight (services/claude.py shortlist_wines). Standard library only.

  build URL --out DIR [--max-pages 3000] [--workers 12]
      Discover product pages from the shop's sitemap(s), fetch each, keep pages
      with product meta tags / schema.org Product, drop what you can't drink (glasses, gift cards, tastings),
      write DIR/catalog.jsonl and DIR/status.json (ready | busy | error).

  search DIR --terms "chenin,vouvray" [--min-price N] [--max-price N] [--limit 25]
      Print matching drinks: id, price, title, start of description.
      A drink matches if any term appears in title or description.

  show DIR ID [ID ...]
      Print the full catalog entries.

  status DIR
      Print status.json.

Limitations (see skills/PORT_PLAN.md §3.3): shops without a sitemap, JS-rendered shops and
bot-protected shops can't be read this way; a crawling tool (e.g. a Firecrawl
MCP server) is needed for those.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import gzip
import hashlib
import html as html_lib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (compatible; drinks-catalog/1.0)"
META_RE = re.compile(r"<meta\s+[^>]*>", re.I)
ATTR_RE = re.compile(r'([\w:-]+)\s*=\s*("([^"]*)"|\'([^\']*)\')')
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
LD_RE = re.compile(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)
LOC_RE = re.compile(r"<loc>\s*(.*?)\s*</loc>", re.S | re.I)

NON_PRODUCT_PATH = re.compile(
    r"/(blog|news|nieuws|actu|journal|magazine|recipes?|recepten|about|over-ons|contact|faq|cart|checkout|account|"
    r"login|search|tag|tags|category|categories|collections?/?$|pages?/|policies|terms|privacy|klantenservice)",
    re.I)
NOT_A_DRINK = re.compile(
    r"\b(glas|glass|glasses|glazen|decanter|karaf|corkscrew|kurkentrekker|opener|gift ?card|cadeaukaart|cadeaubon|"
    r"voucher|tasting|proeverij|workshop|cursus|course|olive oil|olijfolie|chocolate|chocolade|book|boek|"
    r"koeler|cooler|bag|tas|box only|abonnement|subscription)\b", re.I)


def fetch(url: str, timeout: float = 15.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    if url.endswith(".gz") or data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return data


def sitemap_urls(base: str, limit: int) -> list[str]:
    root = f"{urllib.parse.urlsplit(base).scheme}://{urllib.parse.urlsplit(base).netloc}"
    candidates = []
    try:
        robots = fetch(root + "/robots.txt").decode("utf-8", "replace")
        candidates += re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots)
    except Exception:
        pass
    candidates += [root + "/sitemap.xml", root + "/sitemap_index.xml", root + "/sitemap_products_1.xml"]
    seen, pages, queue = set(), [], list(dict.fromkeys(candidates))
    while queue and len(pages) < limit * 3:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        try:
            xml = fetch(sm).decode("utf-8", "replace")
        except Exception:
            continue
        locs = [html_lib.unescape(u) for u in LOC_RE.findall(xml)]
        if "<sitemapindex" in xml.lower():
            # product sitemaps first
            locs.sort(key=lambda u: 0 if re.search(r"product|wijn|wine|vin|bier|beer|drank|drink", u, re.I) else 1)
            queue = locs + queue
        else:
            pages += locs
    pages = [u for u in dict.fromkeys(pages) if not NON_PRODUCT_PATH.search(urllib.parse.urlsplit(u).path)]
    # Prefer product-looking URLs.
    pages.sort(key=lambda u: 0 if re.search(r"/products?/|/wijn|/wine|/vin|/bier|/beer|/drank|/drink|/p/", u, re.I) else 1)
    return pages[:limit]


def parse_product(url: str, page: str) -> dict | None:
    meta: dict[str, str] = {}
    for tag in META_RE.findall(page):
        attrs = {m.group(1).lower(): (m.group(3) if m.group(3) is not None else m.group(4)) for m in ATTR_RE.finditer(tag)}
        key = (attrs.get("property") or attrs.get("name") or attrs.get("itemprop") or "").lower()
        if key and attrs.get("content"):
            meta.setdefault(key, html_lib.unescape(attrs["content"]).strip())
    title = meta.get("og:title")
    if not title:
        m = TITLE_RE.search(page)
        title = html_lib.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else None
    if not title:
        return None
    is_product = any(meta.get(k) for k in ("product:price:amount", "og:price:amount", "product:brand",
                                           "product:availability", "product:retailer_item_id")) \
        or meta.get("og:type", "").lower() == "product"
    price_amount = meta.get("product:price:amount") or meta.get("og:price:amount") or meta.get("price")
    currency = meta.get("product:price:currency") or meta.get("og:price:currency") or meta.get("pricecurrency")
    description = meta.get("og:description") or meta.get("description")
    for block in LD_RE.findall(page):
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        nodes = data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []
        for n in nodes:
            if isinstance(n, dict) and n.get("@type") in ("Product", "IndividualProduct", ["Product"]):
                is_product = True
                description = description or n.get("description")
                offers = n.get("offers")
                if isinstance(offers, list):
                    offers = offers[0] if offers else None
                if isinstance(offers, dict):
                    price_amount = price_amount or str(offers.get("price") or offers.get("lowPrice") or "") or None
                    currency = currency or offers.get("priceCurrency")
    if not is_product:
        return None
    price_value = None
    if price_amount:
        m = re.search(r"\d+(?:[.,]\d+)?", price_amount)
        price_value = float(m.group().replace(",", ".")) if m else None
    return {
        "id": hashlib.sha1(url.encode()).hexdigest()[:10],
        "title": title,
        "price": f"{currency} {price_amount}".strip() if price_amount and currency else price_amount,
        "price_value": price_value,
        "description": re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", description or ""))).strip(),
        "image_url": meta.get("og:image"),
        "product_url": url,
    }


def cmd_build(args) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    status = out / "status.json"

    def set_status(s, detail=""):
        status.write_text(json.dumps({"status": s, "detail": detail, "url": args.url,
                                      "updated": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n")

    set_status("busy", "discovering pages")
    urls = sitemap_urls(args.url, args.max_pages)
    if not urls:
        set_status("error", "no sitemap found or network blocked")
        print("ERROR: could not discover product pages (no sitemap, or network blocked).", file=sys.stderr)
        return 1
    set_status("busy", f"fetching {len(urls)} pages")
    print(f"fetching {len(urls)} candidate pages…", file=sys.stderr)

    def one(u):
        try:
            return parse_product(u, fetch(u).decode("utf-8", "replace"))
        except Exception:
            return None

    products, done = [], 0
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for p in ex.map(one, urls):
            done += 1
            if p:
                products.append(p)
            if done % 200 == 0:
                set_status("busy", f"{done}/{len(urls)} pages, {len(products)} products")
    drinks = [p for p in products if not NOT_A_DRINK.search(p["title"])]
    if not drinks:
        set_status("error", "no drinks found")
        print("ERROR: no drinks found.", file=sys.stderr)
        return 1
    with (out / "catalog.jsonl").open("w", encoding="utf-8") as f:
        for w in drinks:
            f.write(json.dumps(w, ensure_ascii=False) + "\n")
    set_status("ready", f"{len(drinks)} drinks")
    print(f"ready: {len(drinks)} drinks ({len(products) - len(drinks)} other products dropped) -> {out/'catalog.jsonl'}")
    return 0


def load_catalog(d: str) -> list[dict]:
    p = Path(d) / "catalog.jsonl"
    if not p.exists():
        sys.exit(f"no catalog at {p}")
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def cmd_search(args) -> int:
    terms = [t.strip().lower() for t in (args.terms or "").split(",") if t.strip()]
    rows = []
    for w in load_catalog(args.dir):
        hay = (w.get("title", "") + " " + (w.get("description") or "")).lower()
        hits = [t for t in terms if re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", hay)]
        if terms and not hits:
            continue
        pv = w.get("price_value")
        if args.min_price is not None and (pv is None or pv < args.min_price):
            continue
        if args.max_price is not None and (pv is None or pv > args.max_price):
            continue
        score = len(hits) + sum(3 for t in hits if t in w.get("title", "").lower())
        rows.append((score, w))
    rows.sort(key=lambda r: -r[0])
    for _, w in rows[: args.limit]:
        desc = (w.get("description") or "")[:140]
        print(f"[{w['id']}] {w.get('price') or '?':>10}  {w['title']}\n             {desc}")
    print(f"\n{len(rows)} match(es), showing {min(len(rows), args.limit)}", file=sys.stderr)
    return 0


def cmd_show(args) -> int:
    by_id = {w["id"]: w for w in load_catalog(args.dir)}
    for i in args.ids:
        print(json.dumps(by_id.get(i, {"id": i, "error": "not in catalog"}), ensure_ascii=False, indent=2))
    return 0


def cmd_status(args) -> int:
    p = Path(args.dir) / "status.json"
    print(p.read_text() if p.exists() else '{"status": "error", "detail": "no catalog built"}')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("url")
    b.add_argument("--out", required=True)
    b.add_argument("--max-pages", type=int, default=3000)
    b.add_argument("--workers", type=int, default=12)
    s = sub.add_parser("search")
    s.add_argument("dir")
    s.add_argument("--terms", default="")
    s.add_argument("--min-price", type=float)
    s.add_argument("--max-price", type=float)
    s.add_argument("--limit", type=int, default=25)
    sh = sub.add_parser("show")
    sh.add_argument("dir")
    sh.add_argument("ids", nargs="+")
    st = sub.add_parser("status")
    st.add_argument("dir")
    args = ap.parse_args()
    return {"build": cmd_build, "search": cmd_search, "show": cmd_show, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
