#!/usr/bin/env python3
"""Check every documentation link of the catalogue.

Collects the links the guide can produce from data/technologies.json
(technology docs, delivery routes and their sections, the packaging page and
its anchors, option pages, the 2022 AIP document), downloads each page once
with curl and checks that:

  * the page answers with HTTP 200 (after redirects);
  * each anchor used by the guide exists in the page (id="..." or name="...").

Usage:
  python3 tools/check_links.py              # human-readable report
  python3 tools/check_links.py --json       # machine-readable report
  python3 tools/check_links.py --list       # only print the URLs, no network

Exit code: 0 when every link is fine, 1 otherwise.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "data" / "technologies.json"


def collect(cat):
    """{path: {"anchors": set, "from": set}} for every link of the catalogue."""
    links = {}

    def add(path, anchor, src):
        if not path:
            return
        e = links.setdefault(path, {"anchors": set(), "from": set()})
        if anchor:
            e["anchors"].add(anchor)
        e["from"].add(src)

    add(cat["packaging_page"], None, "packaging_page")
    add(cat["legacy_page"]["path"], None, "legacy_page")
    for t in cat["technologies"]:
        tid = t["id"]
        for d in t.get("docs", []):
            add(d[2], None, f"{tid} docs")
        for p in t.get("packaging", []):
            add(cat["packaging_page"], p[0], f"{tid} packaging")
        for r in t.get("routes", []):
            add(r.get("path"), None, f"{tid} route {r['id']}")
            for s in r.get("sections", []):
                add(r.get("path"), s[1], f"{tid} route {r['id']}")
        for o in t.get("options", []):
            add(o.get("path"), None, f"{tid} option {o['id']}")
    return links


def fetch(url, timeout=60):
    """(http_code, body) using curl; code 0 when the request failed."""
    try:
        out = subprocess.run(
            ["curl", "-sSL", "--max-time", str(timeout), "-w", "\n%{http_code}", url],
            capture_output=True)
    except OSError as e:
        return 0, str(e)
    text = out.stdout.decode("utf-8", "replace")
    body, _, code = text.rpartition("\n")
    try:
        return int(code), body
    except ValueError:
        return 0, out.stderr.decode("utf-8", "replace")


def check(base, links, workers=8):
    def one(item):
        path, e = item
        code, body = fetch(base + path)
        ids = set(re.findall(r'\b(?:id|name)\s*=\s*["\']([^"\']+)["\']', body)) if code == 200 else set()
        missing = sorted(a for a in e["anchors"] if code == 200 and a not in ids)
        return {"url": base + path, "status": code, "missing_anchors": missing,
                "used_by": sorted(e["from"])}

    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(one, sorted(links.items())))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--catalogue", default=str(CATALOGUE))
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--list", action="store_true", help="print the URLs without checking them")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args(argv)

    cat = json.loads(Path(a.catalogue).read_text("utf-8"))
    base = cat["base_url"].rstrip("/")
    links = collect(cat)
    if a.list:
        for path, e in sorted(links.items()):
            print(base + path + "".join(f"  #{x}" for x in sorted(e["anchors"])))
        return 0

    res = check(base, links, a.workers)
    bad = [r for r in res if r["status"] != 200 or r["missing_anchors"]]
    if a.json:
        print(json.dumps({"checked": len(res), "anchors": sum(len(e["anchors"]) for e in links.values()),
                          "broken": bad}, ensure_ascii=False, indent=1))
    else:
        for r in bad:
            what = f"HTTP {r['status']}" if r["status"] != 200 else "missing anchors: " + ", ".join(r["missing_anchors"])
            print(f"BROKEN  {r['url']}  ({what})\n        used by: {'; '.join(r['used_by'])}")
        n_anchors = sum(len(e["anchors"]) for e in links.values())
        print(f"{len(res)} pages and {n_anchors} anchors checked, {len(bad)} problem(s).")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
