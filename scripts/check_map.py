#!/usr/bin/env python3
"""
Validate the keyword map and page registry before any page is built.

Usage:  python3 scripts/check_map.py            (run from the repo root or anywhere)
Exit code 1 if any ERROR is found. Warnings do not fail.

Checks
  keyword-map.csv : required columns, no duplicate keywords, valid decision/role, included/merged rows
                    point to a URL in the registry, deferred/excluded rows have a reason,
                    every keyword in keywords/keywords_normalized.csv is present (nothing lost)
  page-registry.csv: required columns, unique URLs, URL format (lowercase, hyphens, trailing slash,
                    max 2 segments), parent exists, family hub exists, valid status/priority/batch,
                    no primary keyword reused, exactly one primary keyword per URL in the map,
                    built/reviewed content pages have an existing research note
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KM = ROOT / "state" / "keyword-map.csv"
REG = ROOT / "state" / "page-registry.csv"
NORM = ROOT / "keywords" / "keywords_normalized.csv"

KM_COLS = ["keyword", "volume", "kd", "cpc", "source", "intent", "scope", "cluster_id",
           "role", "decision", "target_url", "reason"]
REG_COLS = ["url", "page_type", "family", "parent_url", "primary_keyword", "secondary_keywords",
            "questions", "intent", "cluster_id", "priority", "batch", "status", "research_file",
            "updated", "links_needed_from", "notes"]
DECISIONS = {"included", "merged", "deferred", "excluded"}
ROLES = {"primary", "secondary", "question", "none", ""}
STATUSES = {"planned", "researched", "built", "reviewed"}
NO_RESEARCH_TYPES = {"utility", "legal"}
URL_RE = re.compile(r"^/(?:[a-z0-9]+(?:-[a-z0-9]+)*/){0,2}$")

errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def norm_kw(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def read_csv(path, required):
    if not path.exists():
        err(f"{path.relative_to(ROOT)} not found")
        return []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        cols = [c.strip() for c in (reader.fieldnames or [])]
        missing = [c for c in required if c not in cols]
        if missing:
            err(f"{path.relative_to(ROOT)} is missing columns: {', '.join(missing)}")
            return []
        return [{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in reader]


def main():
    km = read_csv(KM, KM_COLS)
    reg = read_csv(REG, REG_COLS)
    if errors:
        report()
        return 1

    # ---------- registry ----------
    urls = Counter(r["url"] for r in reg)
    for u, n in urls.items():
        if n > 1:
            err(f"registry: duplicate url {u} ({n} rows)")
    url_set = set(urls)
    if reg and "/" not in url_set:
        err("registry: home page '/' is missing")

    prim_seen = defaultdict(list)
    for i, r in enumerate(reg, start=2):
        u = r["url"]
        where = f"registry line {i} ({u or 'no url'})"
        if not URL_RE.match(u):
            err(f"{where}: bad URL format - use lowercase, hyphens, leading+trailing slash, max 2 segments")
        if u != "/":
            if not r["parent_url"]:
                err(f"{where}: parent_url is empty")
            elif r["parent_url"] not in url_set:
                err(f"{where}: parent_url {r['parent_url']} is not in the registry")
            segs = [s for s in u.split("/") if s]
            if len(segs) == 2 and f"/{segs[0]}/" not in url_set:
                err(f"{where}: family hub /{segs[0]}/ is missing from the registry")
        if r["status"] not in STATUSES:
            err(f"{where}: status '{r['status']}' must be one of {sorted(STATUSES)}")
        if r["priority"] and not (r["priority"].isdigit() and 1 <= int(r["priority"]) <= 5):
            err(f"{where}: priority must be 1-5")
        if r["batch"] and not r["batch"].isdigit():
            err(f"{where}: batch must be a whole number")
        pk = norm_kw(r["primary_keyword"])
        if pk:
            prim_seen[pk].append(u)
        elif r["page_type"] not in NO_RESEARCH_TYPES:
            warn(f"{where}: no primary_keyword")
        if r["status"] in {"built", "reviewed"} and r["page_type"] not in NO_RESEARCH_TYPES:
            rf = r["research_file"]
            if not rf:
                err(f"{where}: status {r['status']} but research_file is empty")
            elif not (ROOT / rf).exists():
                err(f"{where}: research_file {rf} does not exist")
    for pk, us in prim_seen.items():
        if len(us) > 1:
            err(f"registry: primary keyword '{pk}' used by several URLs: {', '.join(us)} (cannibalization)")

    # ---------- keyword map ----------
    kws = Counter(norm_kw(r["keyword"]) for r in km)
    for k, n in kws.items():
        if not k:
            err("keyword-map: empty keyword cell")
        elif n > 1:
            err(f"keyword-map: duplicate keyword '{k}' ({n} rows) - each keyword gets exactly one row")

    primaries = defaultdict(list)
    url_has_kw = set()
    for i, r in enumerate(km, start=2):
        where = f"keyword-map line {i} ('{r['keyword']}')"
        d, role, t = r["decision"], r["role"], r["target_url"]
        if d not in DECISIONS:
            err(f"{where}: decision '{d}' must be one of {sorted(DECISIONS)}")
            continue
        if role not in ROLES:
            err(f"{where}: role '{role}' must be primary/secondary/question/none")
        if d in {"included", "merged"}:
            if not t:
                err(f"{where}: {d} but target_url is empty")
            elif t not in url_set:
                err(f"{where}: target_url {t} is not in the registry")
            else:
                url_has_kw.add(t)
        if d in {"deferred", "excluded", "merged"} and not r["reason"]:
            err(f"{where}: {d} needs a reason")
        if role == "primary":
            if d != "included":
                err(f"{where}: role primary requires decision included")
            primaries[t].append(norm_kw(r["keyword"]))

    for t, ks in primaries.items():
        if len(ks) > 1:
            err(f"keyword-map: {t} has {len(ks)} primary keywords ({', '.join(ks[:4])}) - exactly one allowed")
    reg_by_url = {r["url"]: r for r in reg}
    for t in url_has_kw:
        if t not in primaries:
            err(f"keyword-map: {t} has keywords but no primary keyword")
        else:
            rp = norm_kw(reg_by_url[t]["primary_keyword"])
            if rp and rp != primaries[t][0]:
                err(f"{t}: registry primary '{rp}' differs from keyword-map primary '{primaries[t][0]}'")
    for r in reg:
        if r["page_type"] not in NO_RESEARCH_TYPES and r["url"] not in url_has_kw and r["url"] != "/":
            warn(f"registry: {r['url']} has no keywords mapped to it")

    # ---------- coverage vs normalized file ----------
    if NORM.exists():
        with NORM.open(newline="", encoding="utf-8") as fh:
            norm = {norm_kw(r["keyword"]) for r in csv.DictReader(fh) if r.get("keyword")}
        missing = sorted(norm - set(kws))
        if missing:
            err(f"coverage: {len(missing)} normalized keywords are missing from keyword-map "
                f"(e.g. {', '.join(missing[:8])}) - every keyword needs a decision")
        extra = [r for r in km if norm_kw(r["keyword"]) not in norm and r["source"] != "claude-research"]
        if extra:
            warn(f"coverage: {len(extra)} keywords are not in the normalized file and not marked "
                 f"source=claude-research (e.g. {', '.join(r['keyword'] for r in extra[:5])})")
    else:
        warn("keywords/keywords_normalized.csv not found - coverage check skipped")

    # ---------- summary ----------
    print("KEYWORD MAP")
    print("  rows:", len(km))
    print("  by decision:", dict(Counter(r["decision"] for r in km)))
    print("  by scope:", dict(Counter(r["scope"] or "(blank)" for r in km).most_common(12)))
    print("PAGE REGISTRY")
    print("  pages:", len(reg))
    print("  by family:", dict(Counter(r["family"] or "(blank)" for r in reg)))
    print("  by status:", dict(Counter(r["status"] for r in reg)))
    report()
    return 1 if errors else 0


def report():
    for w in warnings[:60]:
        print("WARN ", w)
    if len(warnings) > 60:
        print(f"WARN  ... {len(warnings) - 60} more warnings")
    for e in errors[:100]:
        print("ERROR", e)
    if len(errors) > 100:
        print(f"ERROR ... {len(errors) - 100} more errors")
    print(f"\nResult: {len(errors)} error(s), {len(warnings)} warning(s)")


if __name__ == "__main__":
    sys.exit(main())
