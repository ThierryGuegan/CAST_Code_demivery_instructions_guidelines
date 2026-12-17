#!/usr/bin/env python3
"""Produit les instructions de livraison CAST pour une sélection de technologies.
Generates CAST delivery instructions for a selection of technologies.

Sélection / selection :  --select ID[:ROUTE][+OPTION,OPTION...]   (répétable / repeatable)
    python3 tools/cast_delivery.py --select jee:maven+web,db,hibernate --select sql --select mainframe:zos+cics,db2
    python3 tools/cast_delivery.py --list            # ids, routes et options disponibles

Technologie sans analyseur dédié / technology with no dedicated analyzer :
    --not-covered "Delphi / Pascal"   (répétable ; valeurs : voir --list)

Options : --client NOM, --project NOM, --lang fr|en, --format md|pdf|json, -o fichier.md|fichier.pdf
    (le format est déduit de l'extension de -o si --format est absent ; pdf : voir tools/md2pdf.py)
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "data" / "technologies.json").read_text(encoding="utf-8"))
BASE = C["base_url"]
PACK = BASE + C["packaging_page"]
LEG = BASE + C["legacy_page"]["path"]
TECH = {t["id"]: t for t in C["technologies"]}
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
MONTHS = {"fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}


def gen_line(lang, day=None):
    """« Généré le 17 décembre 2026 · Guide de livraison CAST version 1.4.0 »."""
    d = day or datetime.date.today()
    l = I[lang]
    return f"{l['generated']} {d.day} {MONTHS[lang][d.month - 1]} {d.year} · {l['tool']} version {VERSION}"
CATS = C.get("option_categories", [])
NC = [n for g in C["not_covered"] for n in g["items"]]


def by_cat(opts):
    """Regroupe des options par typologie, dans l'ordre du catalogue."""
    g = [(c, [o for o in opts if o.get("cat", "general") == c["id"]]) for c in CATS]
    return [(c, os) for c, os in g if os]
SUPPORT = {"fr": {"étendu": "étendu", "limité": "limité"}, "en": {"étendu": "extended", "limité": "limited"}}
I = {
    "fr": dict(title="Instructions de livraison CAST", client="Client", project="Projet", generated="Généré le", tool="Guide de livraison CAST", table="| Technologie | Route / plateforme | Options |", general="Principes généraux",
               ref="Référence", detail="détail", deliver="À livrer", comp="Compléments", section="section", guide="Guide de livraison",
               support="support", docs="Documentation", fw="Extensions des options cochées", nc="Sans analyseur dédié (à valider avec CAST)", versions="Versions couvertes",
               nopack="pas de section dédiée sur la page de packaging ; suivre les principes généraux et la documentation ci-dessous."),
    "en": dict(title="CAST source code delivery instructions", client="Client", project="Project", generated="Generated on", tool="CAST delivery guide", table="| Technology | Route / platform | Options |", general="General principles",
               ref="Reference", detail="details", deliver="What to deliver", comp="More details", section="section", guide="Delivery guide",
               support="support", docs="Documentation", fw="Extensions for the ticked options", nc="No dedicated analyzer (check with CAST)", versions="Covered versions",
               nopack="no dedicated section on the packaging page; follow the general principles and the documentation below."),
}


def tr(x, lang):
    return x if isinstance(x, str) else x.get(lang) or x["fr"]


def new_sel(t):
    routes = t.get("routes", [])
    r = next((r for r in routes if r.get("default")), routes[0] if routes else None)
    return {"route": r["id"] if r else None, "opts": [o["id"] for o in t.get("options", []) if o.get("default")]}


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


def markdown(res, nc, lang, client="", project=""):
    l = I[lang]
    k = " :" if lang == "fr" else ":"
    q = (lambda x: f"« {x} »") if lang == "fr" else (lambda x: f"“{x}”")
    o = [f"# {l['title']}", ""]
    who = [(x, v.strip()) for x, v in ((l["client"], client), (l["project"], project)) if v and v.strip()]
    if who:
        o += [" · ".join(f"**{x}{k}** {v}" for x, v in who), ""]
    o += [f"_{gen_line(lang)}_", ""]
    o += [l["table"], "|---|---|---|"]
    for r in res:
        o.append(f"| {tr(r['t']['name'], lang)} | {tr(r['route']['name'], lang) if r['route'] else ''} | {', '.join(tr(x['label'], lang) for x in r['options'])} |")
    o += ["", f"## {l['general']}", "", f"{l['ref']}{k} [Step 1 - Package the source code]({PACK})", ""]
    o += [f"- {tr(x, lang)} ([{l['detail']}]({PACK}#{a}))" for a, x in C["general_principles"]]
    for r in res:
        t = r["t"]
        o += ["", f"## {tr(t['name'], lang)}", ""]
        if t.get("versions"):
            o += [f"_{l['versions']}{k} {' ; '.join(f'{x}{k} {y}' for x, y in t['versions'])}_", ""]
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
            o += ["", f"**{l['fw']}{k}**", ""]
            md = lambda x: f"[{tr(x['label'], lang)}]({BASE + x['path']})"
            g = by_cat(fw)
            if len(g) < 2:
                o += [f"- {md(x)}" for x in fw]
            else:
                o += [f"- {tr(c, lang)}{k} {', '.join(md(x) for x in os)}" for c, os in g]
    if nc:
        o += ["", f"## {l['nc']}", "", tr(C["not_covered_note"], lang), ""] + [f"- {n}" for n in nc]
    return "\n".join(o) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--select", action="append", default=[], metavar="ID[:ROUTE][+OPT,...]")
    ap.add_argument("--not-covered", action="append", default=[], metavar="NOM")
    ap.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    ap.add_argument("--client", default="", metavar="NOM", help="nom du client (en tête du rapport)")
    ap.add_argument("--project", default="", metavar="NOM", help="nom du projet ou de l'application")
    ap.add_argument("--lang", choices=["fr", "en"], default="fr")
    ap.add_argument("--format", choices=["md", "pdf", "json"])
    ap.add_argument("-o", "--output")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--list-options", metavar="ID", help="toutes les options d'une technologie")
    a = ap.parse_args()

    if a.list_options:
        if a.list_options not in TECH:
            ap.error(f"technologie inconnue : {a.list_options} (voir --list)")
        print("* = " + ("option principale (visible d'emblée dans la page)" if a.lang == "fr" else "main option (shown directly in the page)"))
        for c, os in by_cat(TECH[a.list_options].get("options", [])):
            print(f"\n[{tr(c, a.lang)}]")
            for o in os:
                print(f"  {o['id']:40} {tr(o['label'], a.lang)}{'  *' if o.get('main') else ''}")
        return
    if a.list:
        for t in C["technologies"]:
            print(f"{t['id']:13} {tr(t['name'], a.lang)}")
            if t.get("routes"):
                print(f"{'':13}   routes  : " + ", ".join(r["id"] + ("*" if r.get("default") else "") for r in t["routes"]))
            if t.get("options"):
                main = [o["id"] for o in t["options"] if o.get("main")]
                more = len(t["options"]) - len(main)
                print(f"{'':13}   options : " + ", ".join(main) + (f" (+{more} : --list-options {t['id']})" if more else ""))
        print("\n--not-covered :")
        for g in C["not_covered"]:
            print(f"  [{tr(g['name'], a.lang)}] " + " | ".join(g["items"]))
        return
    sel, nc = {}, []
    for n in a.not_covered:
        if n not in NC:
            ap.error(f"technologie inconnue : {n} (voir --list)")
        nc.append(n)
    for s in a.select:
        parse_select(s, sel, ap)
    if not sel and not nc:
        ap.error("rien de sélectionné : utilisez --select (voir --list)")
    fmt = a.format or (Path(a.output).suffix.lower().lstrip(".") if a.output else "md")
    fmt = fmt if fmt in ("md", "pdf", "json") else "md"
    if fmt == "pdf":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from md2pdf import md_to_pdf
        pdf = md_to_pdf(markdown(results(sel), nc, a.lang, a.client, a.project), a.lang,
                         " · ".join(x for x in (I[a.lang]["title"], a.client.strip(), a.project.strip()) if x))
        if a.output:
            Path(a.output).write_bytes(pdf)
        else:
            sys.stdout.buffer.write(pdf)
        return
    if fmt == "json":
        out = json.dumps({"version": VERSION, "generated": datetime.date.today().isoformat(), "client": a.client, "project": a.project, "selection": sel, "not_covered": nc}, ensure_ascii=False, indent=2) + "\n"
    else:
        out = markdown(results(sel), nc, a.lang, a.client, a.project)
    if a.output:
        Path(a.output).write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
