#!/usr/bin/env python3
"""Lit des spécifications client et liste les technologies détectées avec les
documents de livraison CAST à suivre.

Usage :
    python3 tools/cast_delivery.py SPEC [SPEC ...] [--add jee,sql] [--remove web]
                                   [--format md|json] [-o rapport.md]

Formats lus : .txt, .md, .csv, .json, .xml, .html, .docx, .xlsx, .pptx (sans dépendance).
"""
import argparse
import html
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = json.loads((ROOT / "data" / "technologies.json").read_text(encoding="utf-8"))
BASE = CATALOG["base_url"]
PACK = BASE + CATALOG["packaging_page"]


def read_spec(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in (".docx", ".xlsx", ".pptx"):
        parts = []
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if name.endswith(".xml") and re.match(r"(word|xl|ppt)/(document|sharedStrings|slides/slide|worksheets/sheet|header|footer|comments)", name):
                    xml = z.read(name).decode("utf-8", "replace")
                    xml = re.sub(r"</(w:p|a:p|si|row)>", "\n", xml)
                    parts.append(html.unescape(re.sub(r"<[^>]+>", " ", xml)))
        return "\n".join(parts)
    text = path.read_text(encoding="utf-8", errors="replace")
    if ext in (".html", ".htm", ".xml"):
        text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return text


def rx(pattern: str):
    return re.compile(pattern, re.IGNORECASE)


def find(patterns, text):
    """Renvoie les extraits du texte qui correspondent aux motifs."""
    hits = []
    for p in patterns:
        m = rx(p).search(text)
        if m:
            hits.append(m.group(0).strip())
    return hits


def cond_ok(conds, text, detected):
    if not conds:
        return True
    for c in conds:
        if c.startswith("@"):
            if c[1:] in detected:
                return True
        elif rx(c).search(text):
            return True
    return False


def analyse(text, add=(), remove=()):
    detected = {}
    for t in CATALOG["technologies"]:
        hits = find(t["keywords"], text)
        if hits:
            detected[t["id"]] = sorted(set(h.lower() for h in hits))
    for i in add:
        detected.setdefault(i, ["(ajout manuel)"])
    for i in remove:
        detected.pop(i, None)

    results = []
    for t in CATALOG["technologies"]:
        if t["id"] not in detected:
            continue
        r = {"id": t["id"], "name": t["name"], "family": t["family"], "evidence": detected[t["id"]],
             "packaging": [], "docs": [], "routes": [], "frameworks": [],
             "legacy": {"section": t["legacy"][0], "bullets": t["legacy"][1]} if t.get("legacy") else None}
        for anchor, conds, bullets in t.get("packaging", []):
            if cond_ok(conds, text, detected):
                r["packaging"].append({"url": f"{PACK}#{anchor}", "bullets": bullets})
        r["docs"] = [{"type": CATALOG["doc_types"][k], "title": title, "url": BASE + path} for k, title, path in t["docs"]]
        routes = t.get("routes", [])
        chosen = [ro for ro in routes if ro["keywords"] and find(ro["keywords"], text)]
        if routes and not chosen:
            chosen = [ro for ro in routes if ro.get("default")]
        for ro in chosen:
            url = BASE + ro["path"]
            r["routes"].append({"name": ro["name"], "url": url, "matched": bool(ro["keywords"] and find(ro["keywords"], text)),
                                "support": ro.get("support"), "note": ro.get("note"),
                                "sections": [{"title": s[0], "url": f"{url}#{s[1]}"} for s in ro["sections"] if cond_ok(s[2], text, detected)]})
        for name, kws, path in t.get("frameworks", []):
            hits = find(kws, text)
            if hits:
                r["frameworks"].append({"name": name, "url": BASE + path, "evidence": sorted(set(h.lower() for h in hits))})
        results.append(r)

    uncovered = [{"name": n, "evidence": sorted(set(h.lower() for h in find(k, text)))}
                 for n, k in CATALOG["not_covered"] if find(k, text)]
    return results, uncovered


def to_markdown(results, uncovered, sources):
    out = ["# Instructions de livraison CAST", ""]
    if sources:
        out += [f"Sources analysées : {', '.join(sources)}", ""]
    out += ["## Technologies détectées", "", "| Technologie | Famille | Indices trouvés |", "|---|---|---|"]
    out += [f"| {r['name']} | {r['family']} | {', '.join(r['evidence'])} |" for r in results]
    if not results:
        out += ["| _aucune_ | | |"]
    out += ["", "## Principes généraux (toutes technologies)", "", f"Référence : [Step 1 - Package the source code]({PACK})", ""]
    out += [f"- {txt} ([détail]({PACK}#{a}))" for a, txt in CATALOG["general_principles"]]
    for r in results:
        out += ["", f"## {r['name']}", ""]
        if r["packaging"]:
            out += ["**À livrer (packaging) :**", ""]
            for p in r["packaging"]:
                out += [f"- {b}" for b in p["bullets"]] + [f"- Section de référence : {p['url']}"]
            out += [""]
        elif not r["legacy"]:
            out += ["**À livrer :** pas de section dédiée sur la page de packaging ; suivre les principes généraux et la documentation ci-dessous.", ""]
        if r["legacy"]:
            lp = CATALOG["legacy_page"]
            label = "Compléments" if r["packaging"] else "À livrer"
            out += [f"**{label} (document 2022, section « {r['legacy']['section']} ») :**", ""]
            out += [f"- {b}" for b in r["legacy"]["bullets"]]
            out += [f"- Référence : [{lp['title']}]({BASE + lp['path']})", ""]
        for ro in r["routes"]:
            tag = "" if ro["matched"] else " (route par défaut, à confirmer avec le client)"
            sup = f" (support {ro['support']})" if ro.get("support") else ""
            out += [f"**Guide de livraison : [{ro['name']}]({ro['url']})**{sup}{tag}", ""]
            if ro.get("note"):
                out += [f"> {ro['note']}", ""]
            out += [f"- [{s['title']}]({s['url']})" for s in ro["sections"]] + [""]
        out += ["**Documentation :**", ""]
        out += [f"- {d['type']} : [{d['title']}]({d['url']})" for d in r["docs"]]
        if r["frameworks"]:
            out += ["", "**Frameworks détectés :**", ""]
            out += [f"- [{f['name']}]({f['url']}) ({', '.join(f['evidence'])})" for f in r["frameworks"]]
    if uncovered:
        out += ["", "## Technologies sans analyseur dédié (à valider avec CAST)", ""]
        out += [f"- {u['name']} ({', '.join(u['evidence'])})" for u in uncovered]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("specs", nargs="*", help="fichiers de spécifications ; '-' ou rien = entrée standard")
    ap.add_argument("--add", default="", help="ids de technologies à ajouter (séparés par des virgules)")
    ap.add_argument("--remove", default="", help="ids de technologies à retirer")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("-o", "--output", help="fichier de sortie (sinon sortie standard)")
    ap.add_argument("--list", action="store_true", help="lister les ids de technologies du catalogue")
    a = ap.parse_args()

    if a.list:
        for t in CATALOG["technologies"]:
            print(f"{t['id']:14} {t['name']}")
        return
    texts, sources = [], []
    for s in a.specs or ["-"]:
        if s == "-":
            texts.append(sys.stdin.read())
        else:
            texts.append(read_spec(Path(s)))
            sources.append(Path(s).name)
    ids = {t["id"] for t in CATALOG["technologies"]}
    add = [i for i in a.add.split(",") if i]
    remove = [i for i in a.remove.split(",") if i]
    unknown = [i for i in add + remove if i not in ids]
    if unknown:
        ap.error(f"ids inconnus : {', '.join(unknown)} (voir --list)")
    results, uncovered = analyse("\n".join(texts), add, remove)
    if a.format == "json":
        res = json.dumps({"technologies": results, "not_covered": uncovered}, ensure_ascii=False, indent=2) + "\n"
    else:
        res = to_markdown(results, uncovered, sources)
    if a.output:
        Path(a.output).write_text(res, encoding="utf-8")
    else:
        sys.stdout.write(res)


if __name__ == "__main__":
    main()
