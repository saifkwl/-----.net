#!/usr/bin/env python3
"""
Audit a multipage site's crawl/index architecture.

Usage:
    python3 audit_site.py https://example.com
    python3 audit_site.py https://example.com --limit 100 --workers 8
    python3 audit_site.py https://example.com --sitemap https://example.com/sitemap-pages.xml

Checks performed:
    - robots.txt: site-wide Disallow, sitemap declaration
    - sitemap: parseable, absolute URLs, lastmod present, nested sitemap indexes
    - per page: HTTP status, redirect chains, title, meta description, canonical,
      robots meta, X-Robots-Tag header, h1 count, word count, JSON-LD types
    - duplicate titles / descriptions / near-identical body text
    - canonical mismatch vs sitemap <loc>
    - internal link graph: inbound counts, orphan pages
    - coverage gaps both ways: in sitemap but unlinked, linked but not in sitemap

Dependencies: requests, beautifulsoup4, lxml
    pip install requests beautifulsoup4 lxml
"""

import argparse
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse, urlunparse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    sys.exit("Missing dependencies. Run: pip install requests beautifulsoup4 lxml")

UA = "Mozilla/5.0 (compatible; IndexAudit/1.0; +architecture-audit)"
SM_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
TIMEOUT = 20

# Thresholds
MIN_INBOUND_LINKS = 3
MIN_WORDS = 300
MAX_TITLE = 60
MAX_DESC = 155


def normalize(url):
    """Normalize for comparison: drop fragment, query, lowercase host, strip trailing slash (except root)."""
    p = urlparse(url)
    path = p.path or "/"
    if len(path) > 1:
        path = path.rstrip("/")
    return urlunparse((p.scheme, p.netloc.lower(), path, "", "", ""))


def same_site(url, root_host):
    return urlparse(url).netloc.lower().replace("www.", "") == root_host


# ---------------------------------------------------------------- fetching

def fetch(session, url):
    try:
        r = session.get(url, timeout=TIMEOUT, allow_redirects=True)
        return r
    except requests.RequestException as e:
        return e


def get_robots(session, base):
    url = urljoin(base, "/robots.txt")
    r = fetch(session, url)
    if isinstance(r, Exception) or r.status_code != 200:
        return {"found": False, "text": "", "sitemaps": [], "blocks_all": False}
    text = r.text
    sitemaps = re.findall(r"(?im)^\s*Sitemap:\s*(\S+)", text)
    # crude: a global Disallow: / under User-agent: *
    blocks_all = False
    agent = None
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if not line:
            continue
        if re.match(r"(?i)^user-agent:", line):
            agent = line.split(":", 1)[1].strip()
        elif re.match(r"(?i)^disallow:", line):
            val = line.split(":", 1)[1].strip()
            if val == "/" and agent in ("*", "Googlebot"):
                blocks_all = True
    return {"found": True, "text": text, "sitemaps": sitemaps, "blocks_all": blocks_all}


def parse_sitemap(session, url, seen=None, depth=0):
    """Return list of (loc, lastmod, priority). Follows sitemap indexes."""
    if seen is None:
        seen = set()
    if url in seen or depth > 3:
        return []
    seen.add(url)

    r = fetch(session, url)
    if isinstance(r, Exception) or r.status_code != 200:
        return []
    try:
        root = ET.fromstring(r.content)
    except ET.ParseError:
        return []

    out = []
    if root.tag.endswith("sitemapindex"):
        for sm in root.findall(f"{SM_NS}sitemap"):
            loc = sm.findtext(f"{SM_NS}loc")
            if loc:
                out.extend(parse_sitemap(session, loc.strip(), seen, depth + 1))
    else:
        for u in root.findall(f"{SM_NS}url"):
            loc = u.findtext(f"{SM_NS}loc")
            if loc:
                out.append({
                    "loc": loc.strip(),
                    "lastmod": (u.findtext(f"{SM_NS}lastmod") or "").strip(),
                    "priority": (u.findtext(f"{SM_NS}priority") or "").strip(),
                })
    return out


# ---------------------------------------------------------------- page analysis

def analyze(session, url, root_host):
    rec = {"url": url, "ok": False, "status": None, "error": None, "redirected_to": None,
           "title": "", "desc": "", "canonical": "", "robots_meta": "", "robots_header": "",
           "h1_count": 0, "words": 0, "jsonld": [], "links": set(), "body_hash": ""}

    r = fetch(session, url)
    if isinstance(r, Exception):
        rec["error"] = type(r).__name__
        return rec

    rec["status"] = r.status_code
    rec["robots_header"] = r.headers.get("X-Robots-Tag", "")
    if r.history:
        rec["redirected_to"] = r.url
    if r.status_code != 200:
        return rec
    if "html" not in r.headers.get("Content-Type", ""):
        return rec

    soup = BeautifulSoup(r.text, "lxml")
    rec["ok"] = True

    if soup.title and soup.title.string:
        rec["title"] = soup.title.string.strip()

    d = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
    if d:
        rec["desc"] = (d.get("content") or "").strip()

    c = soup.find("link", attrs={"rel": re.compile("canonical", re.I)})
    if c:
        rec["canonical"] = (c.get("href") or "").strip()

    rm = soup.find("meta", attrs={"name": re.compile("^robots$", re.I)})
    if rm:
        rec["robots_meta"] = (rm.get("content") or "").strip()

    rec["h1_count"] = len(soup.find_all("h1"))

    for s in soup.find_all("script", attrs={"type": re.compile("ld\\+json", re.I)}):
        for t in re.findall(r'"@type"\s*:\s*"([^"]+)"', s.get_text() or ""):
            rec["jsonld"].append(t)

    main = soup.find("main") or soup.find("article") or soup.body
    if main:
        for tag in main.find_all(["nav", "header", "footer", "script", "style"]):
            tag.decompose()
        text = re.sub(r"\s+", " ", main.get_text(" ", strip=True))
        rec["words"] = len(text.split())
        rec["body_hash"] = hashlib.md5(text[:4000].encode("utf-8", "ignore")).hexdigest()

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        absu = urljoin(url, href)
        if same_site(absu, root_host):
            rec["links"].add(normalize(absu))

    return rec


# ---------------------------------------------------------------- reporting

class Report:
    def __init__(self):
        self.crit, self.warn, self.info = [], [], []

    def c(self, m): self.crit.append(m)
    def w(self, m): self.warn.append(m)
    def i(self, m): self.info.append(m)

    def render(self):
        print()
        for label, items, mark in (("CRITICAL", self.crit, "[!]"),
                                   ("WARNINGS", self.warn, "[~]"),
                                   ("NOTES", self.info, "[i]")):
            if items:
                print(f"{label}")
                print("-" * 66)
                for m in items:
                    print(f"  {mark} {m}")
                print()
        if not self.crit and not self.warn:
            print("No blocking issues found.\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--sitemap", default=None)
    ap.add_argument("--limit", type=int, default=0, help="max pages to fetch (0 = all)")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    base = args.site.rstrip("/")
    if not base.startswith("http"):
        base = "https://" + base
    root_host = urlparse(base).netloc.lower().replace("www.", "")

    session = requests.Session()
    session.headers.update({"User-Agent": UA})
    rep = Report()

    print(f"Auditing {base}")
    print("=" * 66)

    # --- robots.txt
    robots = get_robots(session, base)
    if not robots["found"]:
        rep.w("robots.txt not found or not returning 200.")
    else:
        if robots["blocks_all"]:
            rep.c("robots.txt contains 'Disallow: /' for * or Googlebot — the entire site is blocked from crawling.")
        if not robots["sitemaps"]:
            rep.w("robots.txt does not declare a Sitemap: line.")
        else:
            print(f"robots.txt declares {len(robots['sitemaps'])} sitemap(s).")

    # --- sitemap
    sm_url = args.sitemap or (robots["sitemaps"][0] if robots["sitemaps"] else urljoin(base + "/", "sitemap.xml"))
    entries = parse_sitemap(session, sm_url)
    if not entries:
        rep.c(f"No URLs parsed from sitemap at {sm_url}. Check it exists, returns 200, and is valid XML.")
        rep.render()
        return
    print(f"Sitemap: {len(entries)} URLs from {sm_url}")

    if sum(1 for e in entries if not e["lastmod"]) > len(entries) * 0.5:
        rep.w("More than half of sitemap entries have no <lastmod>.")
    lastmods = Counter(e["lastmod"] for e in entries if e["lastmod"])
    if lastmods and lastmods.most_common(1)[0][1] == len(entries):
        rep.i("Every sitemap entry shares one identical <lastmod>. Google discounts bulk-identical timestamps.")
    if not any(e["loc"].startswith("http") for e in entries):
        rep.c("Sitemap uses relative URLs. <loc> must be absolute.")

    urls = [e["loc"] for e in entries]
    if args.limit:
        urls = urls[:args.limit]
        print(f"Limited to first {len(urls)} URLs.")

    # --- crawl
    print(f"Fetching {len(urls)} pages with {args.workers} workers...")
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        records = list(ex.map(lambda u: analyze(session, u, root_host), urls))

    by_norm = {normalize(r["url"]): r for r in records}
    ok = [r for r in records if r["ok"]]
    print(f"Fetched. {len(ok)}/{len(records)} returned 200 HTML.\n")

    # --- status
    for r in records:
        if r["error"]:
            rep.c(f"{r['url']} — request failed ({r['error']}).")
        elif r["status"] != 200:
            rep.c(f"{r['url']} — HTTP {r['status']}. Sitemaps must list only 200-returning URLs.")
        elif r["redirected_to"] and normalize(r["redirected_to"]) != normalize(r["url"]):
            rep.w(f"{r['url']} redirects to {r['redirected_to']}. List the destination in the sitemap instead.")

    # --- indexability
    for r in ok:
        blob = f"{r['robots_meta']} {r['robots_header']}".lower()
        if "noindex" in blob:
            rep.c(f"{r['url']} — noindex present but URL is in the sitemap. Contradictory signals.")
        if not r["robots_meta"]:
            rep.i(f"{r['url']} — no explicit robots meta tag.")

    # --- canonicals
    for r in ok:
        if not r["canonical"]:
            rep.w(f"{r['url']} — no canonical tag.")
            continue
        if not r["canonical"].startswith("http"):
            rep.w(f"{r['url']} — canonical is relative; use an absolute URL.")
        if normalize(r["canonical"]) != normalize(r["url"]):
            rep.c(f"{r['url']} — canonical points elsewhere ({r['canonical']}). "
                  f"This tells Google not to index this URL.")

    # --- titles and descriptions
    titles, descs = defaultdict(list), defaultdict(list)
    for r in ok:
        if r["title"]:
            titles[r["title"]].append(r["url"])
        else:
            rep.c(f"{r['url']} — missing <title>.")
        if r["desc"]:
            descs[r["desc"]].append(r["url"])
        else:
            rep.w(f"{r['url']} — missing meta description.")

    for t, us in titles.items():
        if len(us) > 1:
            rep.c(f"Duplicate <title> on {len(us)} pages: \"{t[:60]}\" — e.g. {us[0]}, {us[1]}")
    for d, us in descs.items():
        if len(us) > 1:
            rep.w(f"Duplicate meta description on {len(us)} pages — e.g. {us[0]}, {us[1]}")

    long_t = [r["url"] for r in ok if len(r["title"]) > MAX_TITLE]
    if long_t:
        rep.i(f"{len(long_t)} title(s) exceed {MAX_TITLE} chars and may be truncated in results.")
    long_d = [r["url"] for r in ok if len(r["desc"]) > MAX_DESC]
    if long_d:
        rep.i(f"{len(long_d)} meta description(s) exceed {MAX_DESC} chars.")

    # --- structure
    for r in ok:
        if r["h1_count"] == 0:
            rep.w(f"{r['url']} — no <h1>.")
        elif r["h1_count"] > 1:
            rep.i(f"{r['url']} — {r['h1_count']} <h1> elements.")

    # --- content depth and near-duplicates
    thin = [r for r in ok if r["words"] < MIN_WORDS]
    if thin:
        rep.w(f"{len(thin)} page(s) under {MIN_WORDS} words of main content — likely "
              f"'Crawled – currently not indexed'. First: {thin[0]['url']} ({thin[0]['words']} words)")
    hashes = defaultdict(list)
    for r in ok:
        if r["body_hash"]:
            hashes[r["body_hash"]].append(r["url"])
    for h, us in hashes.items():
        if len(us) > 1:
            rep.c(f"{len(us)} pages share near-identical body content — e.g. {us[0]}, {us[1]}")

    # --- structured data
    no_ld = [r["url"] for r in ok if not r["jsonld"]]
    if no_ld:
        rep.i(f"{len(no_ld)} page(s) have no JSON-LD structured data.")
    no_bc = [r["url"] for r in ok if "BreadcrumbList" not in r["jsonld"]]
    if len(no_bc) > len(ok) * 0.5:
        rep.i(f"{len(no_bc)} page(s) lack BreadcrumbList markup — this is what conveys site hierarchy.")

    # --- link graph
    inbound = Counter()
    for r in ok:
        for target in r["links"]:
            if normalize(r["url"]) != target:
                inbound[target] += 1

    # The homepage is the crawl entry point; inbound count is not meaningful for it.
    home = {normalize(base), normalize(base + "/index.html"), normalize(base + "/index.php")}
    orphans = [r["url"] for r in ok
               if inbound[normalize(r["url"])] == 0 and normalize(r["url"]) not in home]
    weak = [(r["url"], inbound[normalize(r["url"])]) for r in ok
            if 0 < inbound[normalize(r["url"])] < MIN_INBOUND_LINKS
            and normalize(r["url"]) not in home]

    if orphans:
        rep.c(f"{len(orphans)} orphan page(s) — in the sitemap but linked from no crawled page. "
              f"These are the classic 'Discovered – currently not indexed' cases. First: {orphans[0]}")
    if weak:
        rep.w(f"{len(weak)} page(s) have fewer than {MIN_INBOUND_LINKS} internal inbound links. "
              f"First: {weak[0][0]} ({weak[0][1]})")

    # --- coverage gaps
    sitemap_set = {normalize(u) for u in urls}
    linked_set = set()
    for r in ok:
        linked_set |= r["links"]
    missing = sorted(linked_set - sitemap_set)
    if missing:
        rep.w(f"{len(missing)} internally-linked URL(s) absent from the sitemap. "
              f"Examples: {', '.join(missing[:5])}")

    # --- summary
    print("SUMMARY")
    print("-" * 66)
    print(f"  Sitemap URLs        {len(entries)}")
    print(f"  Fetched OK          {len(ok)}")
    print(f"  Orphans             {len(orphans)}")
    print(f"  Weakly linked       {len(weak)}")
    print(f"  Thin (<{MIN_WORDS}w)        {len(thin)}")
    print(f"  Duplicate titles    {sum(1 for us in titles.values() if len(us) > 1)}")
    print(f"  Canonical mismatch  {sum(1 for r in ok if r['canonical'] and normalize(r['canonical']) != normalize(r['url']))}")
    print(f"  Linked-not-in-map   {len(missing)}")

    if inbound:
        print("\n  Most-linked pages:")
        for u, n in inbound.most_common(5):
            print(f"    {n:4d}  {u}")

    rep.render()
    print("Interpret findings with references/troubleshooting.md")


if __name__ == "__main__":
    main()
