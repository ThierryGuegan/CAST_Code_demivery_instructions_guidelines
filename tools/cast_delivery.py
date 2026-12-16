#!/usr/bin/env python3
"""Produit les instructions de livraison CAST pour une sélection de technologies.
Generates CAST delivery instructions for a selection of technologies.

Sélection / selection :  --select ID[:ROUTE][+OPTION,OPTION...]   (répétable / repeatable)
    python3 tools/cast_delivery.py --select jee:maven+web,db,hibernate --select sql --select mainframe:zos+cics,db2
    python3 tools/cast_delivery.py --list            # ids, routes et options disponibles

Pré-cochage facultatif depuis des spécifications / optional pre-selection from specifications :
    python3 tools/cast_delivery.py --from-spec cahier.docx [--select ...]

Options : --lang fr|en, --format md|json, -o fichier.md
Formats lus par --from-spec : .txt, .md, .csv, .json, .xml, .html, .docx, .xlsx, .pptx
"""
import argparse
import html
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "data" / "technologies.json").read_text(encoding="utf-8"))
BASE = C["base_url"]
PACK = BASE + C["packaging_page"]
LEG = BASE + C["legacy_page"]["path"]
TECH = {t["id"]: t for t in C["technologies"]}
SUPPORT = {"fr": {"étendu": "étendu", "limité": "limité"}, "en": {"étendu": "extended", "limité": "limited"}}
I = {
    "fr": dict(title="Instructions de livraison CAST", table="| Technologie | Route / plateforme | Options |", general="Principes généraux",
               ref="Référence", detail="détail", deliver="À livrer", comp="Compléments", section="section", guide="Guide de livraison",
               support="support", docs="Documentation", fw="Extensions des options cochées", nc="Sans analyseur dédié (à valider avec CAST)",
               nopack="pas de section dédiée sur la page de packaging ; suivre les principes généraux et la documentation ci-dessous."),
    "en": dict(title="CAST source code delivery instructions", table="| Technology | Route / platform | Options |", general="General principles",
               ref="Reference", detail="details", deliver="What to deliver", comp="More details", section="section", guide="Delivery guide",
               support="support", docs="Documentation", fw="Extensions for the ticked options", nc="No dedicated analyzer (check with CAST)",
               nopack="no dedicated section on the packaging page; follow the general principles and the documentation below."),
}


def tr(x, lang):
    return x if isinstance(x, str) else x.get(lang) or x["fr"]


def new_sel(t):
    routes = t.get("routes", [])
    r = next((r for r in routes if r.get("default")), routes[0] if routes else None)
    return {"route": r["id"] if r else None, "opts": [o["id"] for o in t.get("options", []) if o.get("default")]}


def read_spec(path: Path) -> str:
    if path.suffix.lower() in (".docx", ".xlsx", ".pptx"):
        parts = []
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if re.match(r"(word/(document|header\d*|footer\d*|comments)|xl/(sharedStrings|worksheets/sheet\d+)|ppt/slides/slide\d+)\.xml$", name):
                    xml = re.sub(r"</(w:p|a:p|si|row)>", "\n", z.read(name).decode("utf-8", "replace"))
                    parts.append(html.unescape(re.sub(r"<[^>]+>", " ", xml)))
        return "\n".join(parts)
    text = path.read_text(encoding="utf-8", errors="replace")
    return html.unescape(re.sub(r"<[^>]+>", " ", text)) if path.suffix.lower() in (".html", ".htm", ".xml") else text


def hit(patterns, text):
    return any(re.search(p, text, re.IGNORECASE) for p in patterns or [])


def prefill(text, sel, nc):
    for t in C["technologies"]:
        if not hit(t["keywords"], text):
            continue
        s = sel.setdefault(t["id"], new_sel(t))
        r = next((r for r in t.get("routes", []) if r["keywords"] and hit(r["keywords"], text)), None)
        if r:
            s["route"] = r["id"]
        s["opts"] += [o["id"] for o in t.get("options", []) if o["id"] not in s["opts"] and hit(o["keywords"], text)]
    nc += [n for n, k in C["not_covered"] if n not in nc and hit(k, text)]


def parse_select(spec, sel, ap):
    m = re.fullmatch(r"([\w-]+)(?::([\w-]+))?(?:\+([\w,-]+))?", spec)
    if not m or m.group(1) not in TECH:
        ap.error(f"sélection invalide : {spec} (voir --list)")
    t = TECH[m.group(1)]
    s = sel.setdefault(t["id"], new_sel(t))
    if m.group(2):
        if m.group(2) not in {r["id"] for r in t.get("routes", [])}:
            ap.error(f"route inconnue pour {t['id']} : {m.group(2)} (voir --list)")
        s["route"] = m.group(2)
    for o in (m.group(3) or "").split(","):
        if not o:
            continue
        if o not in {x["id"] for x in t.get("options", [])}:
            ap.error(f"option inconnue pour {t['id']} : {o} (voir --list)")
        if o not in s["opts"]:
            s["opts"].append(o)


def cond_ok(conds, s, sel):
    for c in conds:
        if (c[0] == "@" and c[1:] in sel) or (c[0] == "#" and c[1:] in s["opts"]) or (c.startswith("route:") and s["route"] == c[6:]):
            return True
    return not conds


def results(sel):
    out = []
    for t in C["technologies"]:
        if t["id"] not in sel:
            continue
        s = sel[t["id"]]
        route = next((r for r in t.get("routes", []) if r["id"] == s["route"]), None)
        out.append({"t": t, "route": route,
                    "packaging": [p for p in t.get("packaging", []) if cond_ok(p[1], s, sel)],
                    "sections": [x for x in route["sections"] if cond_ok(x[2], s, sel)] if route else [],
                    "options": [o for o in t.get("options", []) if o["id"] in s["opts"]]})
    return out


def markdown(res, nc, lang):
    l = I[lang]
    k = " :" if lang == "fr" else ":"
    q = (lambda x: f"« {x} »") if lang == "fr" else (lambda x: f"“{x}”")
    o = [f"# {l['title']}", "", l["table"], "|---|---|---|"]
    for r in res:
        o.append(f"| {tr(r['t']['name'], lang)} | {tr(r['route']['name'], lang) if r['route'] else ''} | {', '.join(tr(x['label'], lang) for x in r['options'])} |")
    o += ["", f"## {l['general']}", "", f"{l['ref']}{k} [Step 1 - Package the source code]({PACK})", ""]
    o += [f"- {tr(x, lang)} ([{l['detail']}]({PACK}#{a}))" for a, x in C["general_principles"]]
    for r in res:
        t = r["t"]
        o += ["", f"## {tr(t['name'], lang)}", ""]
        if r["packaging"]:
            o += [f"**{l['deliver']}{k}**", ""]
            for a, _c, bullets in r["packaging"]:
                o += [f"- {tr(b, lang)}" for b in bullets] + [f"- {l['ref']}{k} {PACK}#{a}"]
            o.append("")
        elif not t.get("legacy"):
            o += [f"**{l['deliver']}{k}** {l['nopack']}", ""]
        if t.get("legacy"):
            sec, bullets = t["legacy"]
            o += [f"**{l['comp'] if r['packaging'] else l['deliver']} (2022, {l['section']} {q(tr(sec, lang))}){k}**", ""]
            o += [f"- {tr(b, lang)}" for b in bullets] + [f"- {l['ref']}{k} [{tr(C['legacy_page']['title'], lang)}]({LEG})", ""]
        if r["route"]:
            ro = r["route"]
            sup = f" ({l['support']} {SUPPORT[lang][ro['support']]})" if ro.get("support") else ""
            o += [f"**{l['guide']}{k} [{tr(ro['name'], lang)}]({BASE + ro['path']})**{sup}", ""]
            if ro.get("note"):
                o += [f"> {tr(ro['note'], lang)}", ""]
            o += [f"- [{tr(x[0], lang)}]({BASE + ro['path']}#{x[1]})" for x in r["sections"]] + [""]
        o += [f"**{l['docs']}{k}**", ""]
        o += [f"- {tr(C['doc_types'][typ], lang)}{k} [{tr(title, lang)}]({BASE + p})" for typ, title, p in t["docs"]]
        fw = [x for x in r["options"] if x.get("path")]
        if fw:
            o += ["", f"**{l['fw']}{k}**", ""] + [f"- [{tr(x['label'], lang)}]({BASE + x['path']})" for x in fw]
    if nc:
        o += ["", f"## {l['nc']}", ""] + [f"- {n}" for n in nc]
    return "\n".join(o) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--select", action="append", default=[], metavar="ID[:ROUTE][+OPT,...]")
    ap.add_argument("--from-spec", action="append", default=[], metavar="FICHIER")
    ap.add_argument("--lang", choices=["fr", "en"], default="fr")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("-o", "--output")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    if a.list:
        for t in C["technologies"]:
            print(f"{t['id']:13} {tr(t['name'], a.lang)}")
            if t.get("routes"):
                print(f"{'':13}   routes  : " + ", ".join(r["id"] + ("*" if r.get("default") else "") for r in t["routes"]))
            if t.get("options"):
                print(f"{'':13}   options : " + ", ".join(o["id"] for o in t["options"]))
        return
    sel, nc = {}, []
    for f in a.from_spec:
        prefill(sys.stdin.read() if f == "-" else read_spec(Path(f)), sel, nc)
    for s in a.select:
        parse_select(s, sel, ap)
    if not sel and not nc:
        ap.error("rien de sélectionné : utilisez --select ou --from-spec (voir --list)")
    if a.format == "json":
        out = json.dumps({"selection": sel, "not_covered": nc}, ensure_ascii=False, indent=2) + "\n"
    else:
        out = markdown(results(sel), nc, a.lang)
    if a.output:
        Path(a.output).write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
