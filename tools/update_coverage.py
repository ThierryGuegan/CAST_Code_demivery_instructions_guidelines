#!/usr/bin/env python3
"""Compare the catalogue options with CAST's published coverage data.

CAST publishes the list of supported frameworks per technology as JSON
(the data behind the "Covered technologies" page of doc.castsoftware.com).
This script reads it, compares it with the options of data/technologies.json
and reports, per technology:

  + names present in the coverage data and missing from the catalogue;
  - catalogue options taken from the coverage data that CAST no longer lists.

With --apply, the missing names are added as options (label, category and
documentation link guessed from the coverage entry and the site map); removed
names are only reported, never deleted, so that a manual check comes first.

Usage:
  python3 tools/update_coverage.py                 # download and report
  python3 tools/update_coverage.py --input cov.json --sitemap sitemap.xml
  python3 tools/update_coverage.py --apply         # then: python3 tools/build.py
  python3 tools/update_coverage.py --json          # machine-readable report

Exit code: 0 when the catalogue is up to date, 1 when differences were found
(handy in CI), 2 on error.
"""
import argparse
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "data" / "technologies.json"
BASE = "https://doc.castsoftware.com"
COVERAGE_URL = BASE + "/data/extend_product_extensions_by_technology_linux_windows.json"
SITEMAP_URL = BASE + "/sitemap.xml"

# Coverage group -> catalogue technology receiving the new names.
# For a name already in the catalogue, the technology that holds it wins.
GROUP_TECH = {
    "JEE": "jee", "Android Mobile": "android", "Web": "nodejs", "Mainframe": "mainframe",
    ".NET": "dotnet", "AWS": "aws", "Azure": "azure", "RDBMS": "sql", "NoSQL": "nosql",
    "CFamily": "cpp", "iOS Mobile": "ios", "Google Cloud": "gcp", "Go": "go", "PHP": "php",
    "Python": "python", "Midrange": "midrange", "SAP": "sap-abap", "Shell/CLI": "shell",
    "Oracle Enterprise Solutions": "oracle-forms",
}

# Names that are the technology itself or are covered by a hand-written option.
IGNORE = {
    "JEE", "Android Mobile", "Node.js", "Web", "Mainframe", ".NET", "AWS", "RDBMS", "CFamily",
    "iOS Mobile", "Go", "PHP", "Python", "Midrange", "ABAP", "Shell/CLI", "Batch",
    "Broadcom CA-Easytrieve", "IBM CICS TM", "IBM Cobol", "IBM High Level Assembler", "IBM IMS DC",
    "IBM MQ Series", "IBM PLI", "TSO E REXX", "Oracle Forms", "Oracle Report", "IBM i", "IBM i MQ",
}

# Technologies whose options were written by hand (or come from another CAST
# source): never reported as "no longer listed".
HAND_WRITTEN = {"mainframe", "midrange", "cpp", "sap-abap"}

# Last segment of categoryLocation -> option category (see option_categories).
CATEGORY = {
    "Web Presentation": "ui", "Web Communication": "ui", "Rich Client Presentation": "ui",
    "Terminal Presentation": "ui", "Mobile Communication": "ui",
    "REST Services": "api", "SOAP Services": "api", "WebSocket Services": "api",
    "Socket Services": "api", "Business Logic Communication": "api", "API Gateway": "api",
    "Messaging Services": "msg", "Business Process Services": "msg",
    "Business Logic Coordination": "msg",
    "RDBMS Data Access Services": "sql", "Data Access Services": "sql", "JDBC-ODBC Drivers": "sql",
    "NoSQL Data Access Services": "nosql", "Search & Indexing Services": "nosql",
    "Caching & In Memory Services": "nosql",
    "RDBMS Services": "dbms", "NoSQL Services": "dbms",
    "File Storage": "files", "Mail Services": "out", "Reporting Services": "out",
    "Authentication & Identity": "sec",
    "Business Logic": "logic", "Application Platforms": "logic", "Enterprise Services": "logic",
    "Transaction Manager": "logic", "Script Batch Interfaces": "logic",
    "Monitoring Alerting": "logic",
}


def fetch(url):
    """Download with curl (follows the environment's proxy and CA settings)."""
    try:
        out = subprocess.run(["curl", "-sSfL", "--max-time", "60", url],
                             check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError) as e:
        raise SystemExit(f"error: cannot download {url}: {e}")
    return out.stdout.decode("utf-8")


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def labels(opt):
    lab = opt.get("label")
    return [lab] if isinstance(lab, str) else list((lab or {}).values())


def sitemap_paths(xml):
    paths = []
    for loc in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", xml):
        p = re.sub(r"^https?://[^/]+", "", loc)
        paths.append(p if p.endswith("/") else p + "/")
    return paths


def doc_path(ext_id, paths):
    """Shortest site-map path ending with the extension id, e.g. .../com.castsoftware.jee/."""
    if not ext_id:
        return None
    end = "/" + ext_id.lower() + "/"
    hits = [p for p in paths if p.lower().endswith(end)]
    return min(hits, key=len) if hits else None


def coverage_index(cov):
    """name -> {group, cat, ext} (first entry wins for the group, most frequent category)."""
    idx = {}
    for group, entries in cov.items():
        for e in entries:
            name = (e.get("technology_name") or "").strip()
            if not name or name in IGNORE:
                continue
            loc = (e.get("categoryLocation") or "").split(" / ")[-1].strip()
            item = idx.setdefault(name, {"group": group, "cats": {}, "ext": e.get("id")})
            c = CATEGORY.get(loc, "other")
            item["cats"][c] = item["cats"].get(c, 0) + 1
    for item in idx.values():
        item["cat"] = max(item["cats"], key=item["cats"].get)
    return idx


def compare(cat, cov):
    idx = coverage_index(cov)
    techs = {t["id"]: t for t in cat["technologies"]}
    owner = {}
    for t in cat["technologies"]:
        for o in t.get("options", []):
            for lab in labels(o):
                owner.setdefault(lab.strip(), t["id"])
    report = {}
    for name, item in sorted(idx.items()):
        if name in owner:
            continue
        tid = GROUP_TECH.get(item["group"])
        if tid not in techs:
            tid = "?" + item["group"]
        report.setdefault(tid, {"added": [], "removed": []})["added"].append(
            {"name": name, "cat": item["cat"], "ext": item["ext"], "group": item["group"]})
    # Options copied from the coverage data carry a plain-string label.
    for t in cat["technologies"]:
        if t["id"] in HAND_WRITTEN:
            continue
        for o in t.get("options", []):
            lab = o.get("label")
            if isinstance(lab, str) and lab.strip() not in idx and lab.strip() not in IGNORE:
                report.setdefault(t["id"], {"added": [], "removed": []})["removed"].append(
                    {"name": lab, "id": o["id"]})
    return report


def apply(cat, report, paths):
    techs = {t["id"]: t for t in cat["technologies"]}
    n = 0
    for tid, r in report.items():
        t = techs.get(tid)
        if not t:
            continue
        used = {o["id"] for o in t.get("options", [])}
        for a in r["added"]:
            oid = base = slug(a["name"]) or "option"
            k = 2
            while oid in used:
                oid, k = f"{base}-{k}", k + 1
            used.add(oid)
            opt = {"id": oid, "label": a["name"]}
            p = doc_path(a["ext"], paths)
            if p:
                opt["path"] = p
            opt["main"] = True
            opt["cat"] = a["cat"]
            t.setdefault("options", []).append(opt)
            n += 1
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--input", help="local coverage JSON instead of downloading it")
    ap.add_argument("--sitemap", help="local sitemap.xml (used by --apply for links)")
    ap.add_argument("--catalogue", default=str(CATALOGUE), help="catalogue to compare/update")
    ap.add_argument("--apply", action="store_true", help="add the missing names to the catalogue")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    a = ap.parse_args(argv)

    cov = json.loads(Path(a.input).read_text("utf-8") if a.input else fetch(COVERAGE_URL))
    cat_path = Path(a.catalogue)
    cat = json.loads(cat_path.read_text("utf-8"))
    report = compare(cat, cov)

    if a.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    elif not report:
        print("Catalogue up to date with the CAST coverage data.")
    else:
        for tid, r in sorted(report.items()):
            print(f"{tid}:")
            for x in r["added"]:
                print(f"  + {x['name']}  [{x['cat']}]  ({x['ext']})")
            for x in r["removed"]:
                print(f"  - {x['name']}  (option {x['id']}: no longer listed by CAST)")
        na = sum(len(r["added"]) for r in report.values())
        nr = sum(len(r["removed"]) for r in report.values())
        print(f"\n{na} to add, {nr} no longer listed.")

    if a.apply and report:
        xml = Path(a.sitemap).read_text("utf-8") if a.sitemap else fetch(SITEMAP_URL)
        n = apply(cat, report, sitemap_paths(xml))
        cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", "utf-8")
        print(f"{n} option(s) added to {cat_path.name}; run tools/build.py, then review the diff.")
    return 1 if report else 0


if __name__ == "__main__":
    sys.exit(main())
