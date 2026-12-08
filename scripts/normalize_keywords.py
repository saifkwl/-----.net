#!/usr/bin/env python3
"""
Normalize, deduplicate and rule-cluster keyword exports from any SEO tool.

Handles: zero-width characters, whitespace/case, a leading empty column,
junk rows above the real header, UTF-16/UTF-8-BOM files (Keyword Planner),
and different column names across tools. Every keyword keeps all its sources
and per-source metrics; nothing is summed.

Usage:
  python normalize_keywords.py file1.csv file2.xlsx ... \
      --rules cluster_rules.json --out keywords_normalized

Outputs:
  <out>.csv   keyword, cluster, suggested_path, note, sources (per-source metrics)
  <out>.json  {summary: {...}, keywords: [...]}  for the brief's searchable table
"""
import argparse, csv, io, json, re, sys
from pathlib import Path

ZW = re.compile(r"[\u200b\u200c\u200d\u2060\ufeff\u00ad]")
KEYWORD_COLS = ["keyword", "keywords", "search term", "query", "top queries", "term"]
VOLUME_COLS = ["avg. monthly searches", "search volume", "volume", "avg monthly searches", "impressions",
               "serach volume", "search volumn", "searches", "monthly searches", "monthly volume", "sv", "search vol", "vol", "volume (us)", "volume (nyc)"]  # incl. common typos
KD_COLS = ["keyword difficulty", "kd", "kd %", "difficulty", "competition (indexed value)"]


def clean(text):
    text = ZW.sub("", str(text or ""))
    return re.sub(r"\s+", " ", text).strip()


def read_rows(path):
    p = Path(path)
    if p.suffix.lower() in (".xlsx", ".xls"):
        # Read EVERY sheet (owner files often have one sheet per topic). Sheets are returned as
        # separate tables so each gets its own header detection.
        import pandas as pd
        sheets = pd.read_excel(p, header=None, dtype=str, sheet_name=None)
        return [(name, df.fillna("").values.tolist()) for name, df in sheets.items()]
    raw = p.read_bytes()
    for enc in ("utf-8-sig", "utf-16", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    sample = text[:5000]
    delim = "\t" if sample.count("\t") > sample.count(",") else ","
    return [("", list(csv.reader(io.StringIO(text), delimiter=delim)))]


def find_header(rows):
    """Return (index, column map) of the first row that contains a keyword column."""
    for i, row in enumerate(rows[:50]):
        cells = [clean(c).lower() for c in row]
        kw = next((j for j, c in enumerate(cells) if c in KEYWORD_COLS), None)
        if kw is not None:
            vol = next((j for j, c in enumerate(cells) if c in VOLUME_COLS), None)
            kd = next((j for j, c in enumerate(cells) if c in KD_COLS), None)
            if vol is None:  # fuzzy: any header containing "volume"/"search" that is not the keyword column
                vol = next((j for j, c in enumerate(cells) if j != kw and ("vol" in c or "searches" in c)), None)
            return i, {"kw": kw, "vol": vol, "kd": kd}
    return None, None


def load_rules(path):
    if not path:
        return []
    rules = json.loads(Path(path).read_text(encoding="utf-8"))["rules"]
    for r in rules:
        r["_re"] = re.compile(r["pattern"], re.I)
    return rules


def classify(keyword, rules):
    for r in rules:
        if r["_re"].search(keyword):
            return r["cluster"], r.get("path", ""), r.get("note", "")
    return "Manual intent review", "", "Unassigned. Needs human intent and geography review before inclusion."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--rules")
    ap.add_argument("--out", default="keywords_normalized")
    a = ap.parse_args()

    rules = load_rules(a.rules)
    merged, observations, file_report = {}, 0, []

    tables = [(f, sheet, rows) for f in a.files for sheet, rows in read_rows(f)]
    for f, sheet, rows in tables:
        label = Path(f).name + (f" [{sheet}]" if sheet else "")
        h, cols = find_header(rows)
        if h is None:
            file_report.append({"file": label, "status": "no keyword header found"})
            continue
        if cols["vol"] is None:
            print(f"WARNING: {label}: no volume column recognised (header: {rows[h]}). Volumes = 'not supplied'.", file=sys.stderr)
        count = 0
        for row in rows[h + 1:]:
            if len(row) <= cols["kw"]:
                continue
            kw = clean(row[cols["kw"]]).lower().lstrip(".,;:-_ ")
            if not kw or kw.startswith(("#name", "#ref", "#value", "#n/a", "=")):  # spreadsheet errors / formulas
                continue
            get = lambda k: clean(row[cols[k]]) if cols[k] is not None and len(row) > cols[k] else ""
            entry = merged.setdefault(kw, {"keyword": kw, "sources": []})
            entry["sources"].append({"file": label, "volume": get("vol") or "not supplied",
                                     "kd": get("kd") or "not supplied"})
            count += 1
        observations += count
        file_report.append({"file": label, "status": "ok", "header_row": h + 1,
                            "leading_empty_column": cols["kw"] > 0 and not clean(rows[h][0]),
                            "observations": count})

    out = []
    clusters = {}
    for kw in sorted(merged):
        e = merged[kw]
        e["cluster"], e["suggested_path"], e["note"] = classify(kw, rules)
        clusters[e["cluster"]] = clusters.get(e["cluster"], 0) + 1
        out.append(e)

    summary = {"files": file_report, "observations": observations, "unique_keywords": len(out),
               "clusters": dict(sorted(clusters.items(), key=lambda x: -x[1]))}

    with open(f"{a.out}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["keyword", "cluster", "suggested_path", "note", "sources", "decision", "target_url", "reason"])
        for e in out:
            src = " ; ".join(f'{s["file"]} | Volume: {s["volume"]} | KD: {s["kd"]}' for s in e["sources"])
            w.writerow([e["keyword"], e["cluster"], e["suggested_path"], e["note"], src, "", "", ""])
    Path(f"{a.out}.json").write_text(json.dumps({"summary": summary, "keywords": out}, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    sys.exit(main())
