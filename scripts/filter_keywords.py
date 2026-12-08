#!/usr/bin/env python3
"""
filter_keywords.py — remove junk and too-far locations BEFORE mapping, using keywords/areas.csv.

Run after normalize_keywords.py:
    python3 scripts/filter_keywords.py
Inputs : keywords/keywords_normalized.csv, keywords/areas.csv, site.config.yaml (business.licenses)
Outputs: keywords/keywords_filtered.csv  - every keyword + auto_flag, auto_reason, place, tier, license_key
         keywords/removed_keywords.csv   - junk / far / brand-candidate rows (for the owner to see)

auto_flag values
  junk          not a roofing-service search (rooftop bars, jobs, car roofs, DIY retail, ...)
  brand         looks like another company's name (Claude confirms)
  far           place is too far from NYC (outside ~45 miles / ~1 hour) or another state/country
  review-geo    state-level NJ/CT etc. - Claude decides
  gated         place is in range but that county/state license is not marked as held in site.config.yaml
                (business.licenses.<key>: the number, or "held")
  in-area       NYC or an enabled nearby area
  no-place      no place name detected (normal for most keywords)
Nothing is deleted: the mapping step turns junk/far/brand into decision=excluded with the reason.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NORM = ROOT / "keywords" / "keywords_normalized.csv"
AREAS = ROOT / "keywords" / "areas.csv"
CONFIG = ROOT / "site.config.yaml"
OUT = ROOT / "keywords" / "keywords_filtered.csv"
REMOVED = ROOT / "keywords" / "removed_keywords.csv"

# --- junk: searches that are not someone looking for a roofer -------------------------------
JUNK = [
    (r"\broof ?top (bar|bars|restaurant|restaurants|lounge|dining|brunch|pool|party|parties|cinema|movie|movies|film|hotel|hotels|venue|venues|event|events|wedding venue|apartment|apartments|for rent|views?)\b", "rooftop venue / real estate, not roofing"),
    (r"\b(rooftop|roof top) (nyc|in nyc|manhattan|brooklyn)$", "rooftop venue search"),
    (r"\b(jobs?|hiring|careers?|salary|salaries|wage|wages|pay rate|apprentice(ship)?|union local|indeed|glassdoor)\b", "job seeker"),
    (r"\b(roofing|roofer) (school|course|courses|class|classes|training|license test|exam)\b", "training / licensing, not a customer"),
    (r"\b(home depot|lowes|lowe's|menards|amazon|walmart|harbor freight)\b", "DIY retail shopping"),
    (r"\b(car|truck|van|suv|jeep|vehicle) roof\b|\broof ?(rack|racks|box|cargo|top tent|bars)\b|\b(sunroof|moonroof|headliner|convertible top)\b|\brooftop tent\b", "vehicle roof"),
    (r"\broof of (the )?mouth\b|\bmouth roof\b", "anatomy"),
    (r"\b(fiddler on the roof|red roof inn|red roof|raise the roof|raising the roof|roofie|roofies|cat on a hot tin roof|up on the roof)\b", "entertainment / brand name"),
    (r"\b(minecraft|roblox|lego|sims|fortnite|clipart|clip art|png|svg|drawing|coloring|cartoon|emoji|meme|lyrics|song|crossword|synonym|costume)\b", "not a service search"),
    (r"\b(dog ?house|bird ?house|chicken coop|doll ?house|gingerbread)\b", "toy / pet structure"),
    (r"\b(free|cheap) roofing materials? (near me)?$|\bscrap metal\b|\bused roofing\b", "materials bargain hunting"),
]
JUNK = [(re.compile(p, re.I), why) for p, why in JUNK]
BRAND = re.compile(r"\b(inc|llc|corp|corporation|ltd|co\.|& sons|and sons|bros|brothers)\b", re.I)


def read_licenses():
    """Return dict of business.licenses from site.config.yaml (tiny indentation parser)."""
    lic = {}
    if not CONFIG.exists():
        return lic
    in_block, base = False, None
    for raw in CONFIG.read_text(encoding="utf-8").splitlines():
        line = re.sub(r"\s+#.*$", "", raw).rstrip()
        if not line.strip():
            continue
        ind = len(line) - len(line.lstrip())
        if re.match(r"^\s*licenses:\s*$", line):
            in_block, base = True, ind
            continue
        if in_block:
            if ind <= base:
                break
            m = re.match(r"^\s*([a-z_]+):\s*\"?([^\"]*)\"?\s*$", line)
            if m:
                lic[m.group(1)] = m.group(2).strip()
    return lic


# Kit v2 (lesson D4/D5): place names that exist in many US states. Without a NY context word in the keyword
# their volume is national, so they are flagged review-geo (usually out-of-market) instead of in-area.
AMBIGUOUS_PLACES = {"summit", "freeport", "oceanside", "long beach", "glendale", "williamsburg", "elmhurst",
                    "richmond hill", "lawrence", "huntington", "chelsea", "jamaica", "union", "clifton", "princeton",
                    "manchester", "springfield", "franklin", "harrison", "bedford", "orange", "middletown", "ridgewood",
                    "rahway", "kingston", "newburgh", "woodbury", "garden city", "greenwich", "rye"}
NY_CONTEXT = re.compile(r"\b(ny|nyc|new york|brooklyn|queens|bronx|manhattan|staten island|long island|li|"
                        r"nassau|suffolk|westchester|rockland|nj|new jersey|ct|connecticut|fairfield)\b", re.I)
# Generic words that must never be read as places (first site: "checking", "final", "spring" …).
# Kit v2.1: "ny" / "new york" alone is a STATE word. "metal roofing batavia ny" matched only "ny" and was read as NYC.
# If the only place found is ny/new york and the keyword has another unknown word, flag review-geo (usually upstate).
STATE_ONLY = {"ny", "new york"}
GENERIC_WORDS = set("""roof roofs roofing roofer roofers contractor contractors company companies installation install installer installers
installing prices price pricing cost costs best in near me city new york ny nyc affordable custom brands brand for of the a repair
repairs replacement replace snow guards guard standing seam commercial residential corrugated panels panel shingles shingle
copper tin steel metal coating paint services service quote quotes estimate estimates top local how much is does do and with on
to area areas emergency inspection inspections leak leaks flat rubber tpo epdm slate tile asphalt gutter gutters""".split())
NOT_PLACES = {"checking", "final", "spring", "yearly", "selling", "surveys", "evaluation", "commerce", "liberty", "progress"}


def main():
    if not NORM.exists():
        sys.exit("keywords/keywords_normalized.csv not found - run normalize_keywords.py first")
    areas = list(csv.DictReader(AREAS.open(encoding="utf-8")))
    areas.sort(key=lambda a: -len(a["place"]))               # longest names first
    patt = [(re.compile(r"(?<![a-z0-9])" + re.escape(a["place"]) + r"(?![a-z0-9])", re.I), a) for a in areas]
    licenses = read_licenses()
    lic_names = {"nassau": "Nassau County home improvement license", "westchester": "Westchester County home improvement license",
                 "suffolk": "Suffolk County home improvement license", "rockland": "Rockland County home improvement license",
                 "nj": "New Jersey home improvement contractor registration", "ct": "Connecticut home improvement contractor registration"}
    lic_cfg_key = {"nassau": "nassau", "westchester": "westchester", "suffolk": "suffolk", "rockland": "rockland",
                   "nj": "new_jersey", "ct": "connecticut"}
    allowed_keys = {"nyc"} | {k for k, cfg in lic_cfg_key.items() if licenses.get(cfg)}

    rows = list(csv.DictReader(NORM.open(encoding="utf-8")))
    out = []
    tier_rank = {"core": 0, "near": 1, "outer": 2}
    for r in rows:
        kw = r["keyword"].lower()
        flag, reason, place, tier, lkey = "no-place", "", "", "", ""
        junk = next((why for rx, why in JUNK if rx.search(kw)), None)
        if junk:
            flag, reason = "junk", junk
        else:
            masked = kw; found = []
            for rx, a in patt:
                if rx.search(masked):
                    found.append(a)
                    masked = rx.sub(" ", masked)               # longer names win over their parts
            # drop matches that are generic words used as words, not places (e.g. "spring roof check")
            found = [a for a in found if a["place"].lower() not in NOT_PLACES or NY_CONTEXT.search(kw)]
            if found and not NY_CONTEXT.search(kw) and all(a["place"].lower() in AMBIGUOUS_PLACES for a in found):
                a = found[0]
                flag, reason = "review-geo", (f"'{a['place']}' exists in many states and the keyword has no NY/NJ/CT context "
                                              f"(national volume) - usually out-of-market")
                place, tier, lkey = a["place"], a["tier"], a["license_key"]
                found = []
                out.append({**r, "auto_flag": flag, "auto_reason": reason, "place": place, "tier": tier, "license_key": lkey})
                continue
            if found and all(a["place"].lower() in STATE_ONLY for a in found):
                extra = [t for t in re.findall(r"[a-z0-9&']+", kw) if t not in GENERIC_WORDS]
                if extra or "western new york" in kw or "upstate" in kw:
                    a = found[0]
                    out.append({**r, "auto_flag": "review-geo", "auto_reason": (f"only the state word '{a['place']}' matched; "
                                f"'{' '.join(extra)}' is probably a place/company outside NYC - usually out-of-market"),
                                "place": a["place"], "tier": "review", "license_key": ""})
                    continue
            if found:
                far = [a for a in found if a["tier"] == "far"]
                rev = [a for a in found if a["tier"] == "review"]
                specific = [a for a in found if a["tier"] in tier_rank]
                if far:
                    a = far[0]; flag, reason = "far", f"out-of-market: {a['place']} ({a['note']})"
                elif rev and not specific:
                    a = rev[0]; flag, reason = "review-geo", f"state-level place '{a['place']}': {a['note']}"
                else:
                    a = sorted(specific, key=lambda x: tier_rank.get(x["tier"], 9))[-1]   # the farthest in-range place decides
                    if a["license_key"] in allowed_keys:
                        flag, reason = "in-area", f"{a['county']} {a['state']} ({a['tier']})"
                    else:
                        flag = "gated"
                        reason = (f"{a['place']} is in range ({a['tier']}) but the {lic_names.get(a['license_key'], a['license_key'])} is not marked "
                                  f"in site.config.yaml (business.licenses.{lic_cfg_key.get(a['license_key'], a['license_key'])}: number or \"held\")")
                place, tier, lkey = a["place"], a["tier"], a["license_key"]
            elif BRAND.search(kw):
                flag, reason = "brand", "looks like a company name - confirm and exclude"
        out.append({**r, "auto_flag": flag, "auto_reason": reason, "place": place, "tier": tier, "license_key": lkey})

    cols = list(rows[0].keys()) + ["auto_flag", "auto_reason", "place", "tier", "license_key"] if rows else []
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(out)
    removed = [o for o in out if o["auto_flag"] in {"junk", "far", "brand"}]
    with REMOVED.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["keyword", "auto_flag", "auto_reason", "sources"], extrasaction="ignore")
        w.writeheader(); w.writerows(removed)

    c = Counter(o["auto_flag"] for o in out)
    print(f"keywords: {len(out)}")
    for k in ["in-area", "no-place", "gated", "review-geo", "far", "junk", "brand"]:
        print(f"  {k:<11} {c.get(k, 0)}")
    gated = Counter(o["license_key"] for o in out if o["auto_flag"] == "gated")
    if gated:
        print("gated (license not marked held):", dict(gated))
    print(f"licenses set in config: {sorted(k for k in allowed_keys if k != 'nyc') or 'none'}")
    print(f"wrote {OUT.relative_to(ROOT)} and {REMOVED.relative_to(ROOT)} ({len(removed)} removed)")


if __name__ == "__main__":
    main()
