#!/usr/bin/env python3
"""Produit les instructions de livraison CAST pour une sélection de technologies.
Generates CAST delivery instructions for a selection of technologies.

Sélection / selection :  --select ID[:ROUTE][+OPTION,OPTION...]   (répétable / repeatable)
    python3 tools/cast_delivery.py --select jee:maven+web,db,hibernate --select sql --select mainframe:zos+cics,db2
    python3 tools/cast_delivery.py --list            # ids, routes et options disponibles

Technologie sans analyseur dédié / technology with no dedicated analyzer :
    --not-covered "Delphi / Pascal"   (répétable ; valeurs : voir --list)

Sélection enregistrée par la page (« Enregistrer la sélection ») :
    python3 tools/cast_delivery.py --from selection-cast-acme.json -o livraison.pdf

Options : --client NOM, --project NOM, --answers TEXTE, --note TEXTE, --tech-note ID=TEXTE, --lang fr|en,
    --format md|pdf|json|zip|questions, -o fichier
    (le format est déduit de l'extension de -o si --format est absent ;
     zip = arborescence de livraison, questions = questionnaire client, json = sélection réutilisable)
"""
import argparse
import datetime
import io
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "data" / "technologies.json").read_text(encoding="utf-8"))
BASE = C["base_url"]
PACK = BASE + C["packaging_page"]
LEG = BASE + C["legacy_page"]["path"]
TECH = {t["id"]: t for t in C["technologies"]}
FORMATS = ["md", "pdf", "json", "zip", "questions"]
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
               nopack="Pas de section dédiée sur la page de packaging : suivre les principes généraux et la documentation ci-dessous.",
               product="Produit", notes="Notes", selected="Sélection", questions="Questions à poser au client", gen_questions="Questions générales à poser au client", answers="Réponse aux questions",
               zip_readme="Déposer ici les sources de cette technologie, telles que décrites ci-dessous.",
               zip_root="Un dossier de premier niveau par technologie. Le rapport complet est dans LIVRAISON.md, les questions dans QUESTIONS.md."),
    "en": dict(title="CAST source code delivery instructions", client="Client", project="Project", generated="Generated on", tool="CAST delivery guide", table="| Technology | Route / platform | Options |", general="General principles",
               ref="Reference", detail="details", deliver="What to deliver", comp="More details", section="section", guide="Delivery guide",
               support="support", docs="Documentation", fw="Extensions for the ticked options", nc="No dedicated analyzer (check with CAST)", versions="Covered versions",
               nopack="No dedicated section on the packaging page: follow the general principles and the documentation below.",
               product="Product", notes="Notes", selected="Selection", questions="Questions to ask the client", gen_questions="General questions to ask the client", answers="Answers to the questions",
               zip_readme="Put the source files of this technology here, as described below.",
               zip_root="One top-level folder per technology. The full report is in DELIVERY.md, the questions in QUESTIONS.md."),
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
    # Cases liées (catalogue « linked ») : comme dans la page, cocher l'une coche les autres.
    for ref in [t["id"]] + [f"{t['id']}#{o}" for o in s["opts"]]:
        for g in C.get("linked", []):
            if ref in g:
                for r in g:
                    tid, _, opt = r.partition("#")
                    rs = sel.setdefault(tid, new_sel(TECH[tid]))
                    if opt and opt not in rs["opts"]:
                        rs["opts"].append(opt)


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


class Report:
    """Une sélection et tout ce qui l'accompagne ; produit les mêmes textes que la page."""

    def __init__(self, sel, nc, lang="fr", client="", project="", notes=None, answers=""):
        self.sel, self.nc, self.lang = sel, nc, lang
        self.client, self.project = (client or "").strip(), (project or "").strip()
        self.notes = {k: v.strip() for k, v in (notes or {}).items() if isinstance(v, str) and v.strip()}
        self.answers = answers.strip() if isinstance(answers, str) else ""
        self.l, self.k = I[lang], (" :" if lang == "fr" else ":")
        self.res = results(sel)

    def q(self, x):
        return f"« {x} »" if self.lang == "fr" else f"“{x}”"

    def who(self):
        return [(x, v) for x, v in ((self.l["client"], self.client), (self.l["project"], self.project)) if v]

    def product_name(self):
        return "CAST Imaging (V3)"

    def show_legacy(self, r):
        """Consignes 2022 (AIP V2) : seulement quand c'est la seule consigne disponible."""
        return bool(r["t"].get("legacy")) and not r["packaging"]

    def gen_questions(self):
        """Questions générales du catalogue, suivies de la réponse saisie (texte libre)."""
        o = [f"- {tr(x, self.lang)}" for x in C["general_questions"]]
        if self.answers:
            o += ["", f"**{self.l['answers']}{self.k}**", "", *self.quote(self.answers)]
        return o

    def quote(self, text):
        return [f"> {x}" for x in text.split("\n")]

    def sel_line(self, r):
        t, lang = r["t"], self.lang
        parts = [tr(r["route"]["name"], lang)] if r["route"] and len(t.get("routes", [])) > 1 else []
        return " · ".join(parts + [tr(o["label"], lang) for o in r["options"]])

    def head(self):
        l, k = self.l, self.k
        o = [f"# {l['title']}", ""]
        if self.who():
            o += [" · ".join(f"**{x}{k}** {v}" for x, v in self.who()), ""]
        o += [f"**{l['product']}{k}** {self.product_name()}", "", f"_{gen_line(self.lang)}_", ""]
        if self.notes.get(""):
            o += [f"**{l['notes']}{k}**", "", *self.quote(self.notes[""]), ""]
        return o

    def tech(self, r):
        l, k, lang, t = self.l, self.k, self.lang, r["t"]
        o = []
        if t.get("versions"):
            o += [f"_{l['versions']}{k} {' ; '.join(f'{x}{k} {y}' for x, y in t['versions'])}_", ""]
        if self.sel_line(r):
            o += [f"**{l['selected']}{k}** {self.sel_line(r)}", ""]
        if r["packaging"]:
            o += [f"**{l['deliver']}{k}**", ""]
            for a, _c, bullets in r["packaging"]:
                o += [f"- {tr(b, lang)}" for b in bullets] + [f"- {l['ref']}{k} {PACK}#{a}"]
            o.append("")
        elif not t.get("legacy"):
            o += [f"**{l['deliver']}{k}** {l['nopack']}", ""]
        if self.show_legacy(r):
            sec, bullets = t["legacy"]
            o += [f"**{l['comp'] if r['packaging'] else l['deliver']} (AIP V2, 2022, {l['section']} {self.q(tr(sec, lang))}){k}**", ""]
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
        if self.notes.get(t["id"]):
            o += ["", f"**{l['notes']}{k}**", "", *self.quote(self.notes[t["id"]])]
        if t.get("questions"):
            o += ["", f"**{l['questions']}{k}**", ""] + [f"- {tr(x, lang)}" for x in t["questions"]]
        return o

    def markdown(self):
        l, k, lang = self.l, self.k, self.lang
        o = self.head() + [l["table"], "|---|---|---|"]
        for r in self.res:
            o.append(f"| {tr(r['t']['name'], lang)} | {tr(r['route']['name'], lang) if r['route'] else ''} | {', '.join(tr(x['label'], lang) for x in r['options'])} |")
        o += ["", f"## {l['general']}", "", f"{l['ref']}{k} [Step 1 - Package the source code]({PACK})", ""]
        o += [f"- {tr(x, lang)} ([{l['detail']}]({PACK}#{a}))" for a, x in C["general_principles"]]
        o += ["", f"## {l['gen_questions']}", ""] + self.gen_questions()
        for r in self.res:
            o += ["", f"## {tr(r['t']['name'], lang)}", ""] + self.tech(r)
        if self.nc:
            o += ["", f"## {l['nc']}", "", tr(C["not_covered_note"], lang), ""] + [f"- {n}" for n in self.nc]
        return "\n".join(o) + "\n"

    def questions(self):
        l, k, lang = self.l, self.k, self.lang
        o = [f"# {l['questions']}", ""]
        if self.who():
            o += [" · ".join(f"**{x}{k}** {v}" for x, v in self.who()), ""]
        o += [f"_{gen_line(lang)}_", "", f"## {l['gen_questions']}", ""] + self.gen_questions()
        for r in self.res:
            if r["t"].get("questions"):
                o += ["", f"## {tr(r['t']['name'], lang)}", ""] + [f"- {tr(x, lang)}" for x in r["t"]["questions"]]
        return "\n".join(o) + "\n"

    def base_name(self, base=None):
        w = "-".join(x for x in (slug(self.client), slug(self.project)) if x)
        base = base or ("livraison-cast" if self.lang == "fr" else "cast-delivery")
        return base + (f"-{w}" if w else "")

    def footer(self):
        return " · ".join(x for x in (self.l["title"], self.client, self.project) if x)

    def selection_json(self):
        return json.dumps({"tool": "cast-delivery-guide", "version": VERSION, "generated": datetime.date.today().isoformat(),
                           "lang": self.lang, "client": self.client, "project": self.project,
                           "selection": self.sel, "not_covered": self.nc, "notes": self.notes, "answers": self.answers}, ensure_ascii=False, indent=2) + "\n"

    def skeleton(self):
        """Fichiers de l'arborescence de livraison : un dossier de premier niveau par technologie."""
        l, lang = self.l, self.lang
        root = self.base_name() + "/"
        dirs = [(r["t"]["id"], tr(r["t"]["name"], lang)) for r in self.res]
        dirs += [(("autres-" if lang == "fr" else "other-") + slug(n), n) for n in self.nc]
        files = [(root + "README.md", "\n".join(self.head() + [l["zip_root"], ""] + [f"- `{d}/` : {n}" for d, n in dirs]) + "\n"),
                 (root + ("LIVRAISON.md" if lang == "fr" else "DELIVERY.md"), self.markdown()),
                 (root + "QUESTIONS.md", self.questions())]
        for r in self.res:
            files.append((f"{root}{r['t']['id']}/README.md", "\n".join([f"# {tr(r['t']['name'], lang)}", "", l["zip_readme"], ""] + self.tech(r)) + "\n"))
        for (d, n) in dirs[len(self.res):]:
            files.append((f"{root}{d}/README.md", "\n".join([f"# {n}", "", l["zip_readme"], "", tr(C["not_covered_note"], lang)]) + "\n"))
        return files

    def zip(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
            for name, text in self.skeleton():
                z.writestr(name, text.encode("utf-8"))
        return buf.getvalue()


def slug(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40]


def markdown(res, nc, lang, client="", project=""):
    """Compatibilité : rapport Markdown pour une sélection (produit V3, sans notes)."""
    r = Report({}, nc, lang, client, project)
    r.res = res
    return r.markdown()


def load_selection(path, ap):
    """Lit un fichier de sélection enregistré par la page (ou par --format json)."""
    try:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        assert isinstance(d, dict) and isinstance(d.get("selection"), dict)
    except Exception:
        ap.error(f"fichier de sélection illisible : {path}")
    sel = {}
    for tid, v in d["selection"].items():
        t = TECH.get(tid)
        if not t or not isinstance(v, dict):
            continue
        s = new_sel(t)
        if v.get("route") in {r["id"] for r in t.get("routes", [])}:
            s["route"] = v["route"]
        ids = {o["id"] for o in t.get("options", [])}
        s["opts"] = [o for o in v.get("opts", []) if o in ids]
        sel[tid] = s
    notes = {k: v for k, v in (d.get("notes") or {}).items() if (k == "" or k in TECH) and isinstance(v, str)}
    nc = [n for n in d.get("not_covered", []) if n in NC]
    return sel, nc, d.get("client") or "", d.get("project") or "", notes, next((v for v in (d.get("answers"), d.get("questions")) if isinstance(v, str)), ""), d.get("lang")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--select", action="append", default=[], metavar="ID[:ROUTE][+OPT,...]")
    ap.add_argument("--not-covered", action="append", default=[], metavar="NOM")
    ap.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    ap.add_argument("--client", default="", metavar="NOM", help="nom du client (en tête du rapport)")
    ap.add_argument("--project", default="", metavar="NOM", help="nom du projet ou de l'application")
    ap.add_argument("--lang", choices=["fr", "en"])
    ap.add_argument("--from", dest="from_file", metavar="FICHIER.json", help="sélection enregistrée par la page (« Enregistrer la sélection ») ou par --format json")
    ap.add_argument("--answers", metavar="TEXTE", help="réponse aux questions générales, reprise sous ces questions")
    ap.add_argument("--note", metavar="TEXTE", help="notes générales, reprises dans le rapport")
    ap.add_argument("--tech-note", action="append", default=[], metavar="ID=TEXTE", help="notes pour une technologie (répétable)")
    ap.add_argument("--format", choices=FORMATS)
    ap.add_argument("-o", "--output")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--list-options", metavar="ID", help="toutes les options d'une technologie")
    a = ap.parse_args()
    lg = a.lang or "fr"

    if a.list_options:
        if a.list_options not in TECH:
            ap.error(f"technologie inconnue : {a.list_options} (voir --list)")
        print("* = " + ("option principale (visible d'emblée dans la page)" if lg == "fr" else "main option (shown directly in the page)"))
        for c, os in by_cat(TECH[a.list_options].get("options", [])):
            print(f"\n[{tr(c, lg)}]")
            for o in os:
                print(f"  {o['id']:40} {tr(o['label'], lg)}{'  *' if o.get('main') else ''}")
        return
    if a.list:
        for t in C["technologies"]:
            print(f"{t['id']:13} {tr(t['name'], lg)}")
            if t.get("routes"):
                print(f"{'':13}   routes  : " + ", ".join(r["id"] + ("*" if r.get("default") else "") for r in t["routes"]))
            if t.get("options"):
                main = [o["id"] for o in t["options"] if o.get("main")]
                more = len(t["options"]) - len(main)
                print(f"{'':13}   options : " + ", ".join(main) + (f" (+{more} : --list-options {t['id']})" if more else ""))
        print("\n--not-covered :")
        for g in C["not_covered"]:
            print(f"  [{tr(g['name'], lg)}] " + " | ".join(g["items"]))
        return
    sel, nc, client, project, notes, answers, lang = {}, [], "", "", {}, "", None
    if a.from_file:
        sel, nc, client, project, notes, answers, lang = load_selection(a.from_file, ap)
    for n in a.not_covered:
        if n not in NC:
            ap.error(f"technologie inconnue : {n} (voir --list)")
        if n not in nc:
            nc.append(n)
    for s in a.select:
        parse_select(s, sel, ap)
    for spec in a.tech_note:
        tid, _, text = spec.partition("=")
        if tid not in TECH or not text:
            ap.error(f"--tech-note attend ID=TEXTE : {spec}")
        notes[tid] = text
    if a.note:
        notes[""] = a.note
    if not sel and not nc:
        ap.error("rien de sélectionné : utilisez --select ou --from (voir --list)")
    rep = Report(sel, nc, a.lang or lang if (a.lang or lang) in ("fr", "en") else "fr",
                 a.client or client, a.project or project, notes, a.answers if a.answers is not None else answers)
    fmt = a.format or (Path(a.output).suffix.lower().lstrip(".") if a.output else "md")
    fmt = fmt if fmt in FORMATS else "md"
    if fmt == "pdf":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from md2pdf import md_to_pdf
        data = md_to_pdf(rep.markdown(), rep.lang, rep.footer())
    elif fmt == "zip":
        data = rep.zip()
    elif fmt == "json":
        data = rep.selection_json().encode("utf-8")
    elif fmt == "questions":
        data = rep.questions().encode("utf-8")
    else:
        data = rep.markdown().encode("utf-8")
    if a.output:
        Path(a.output).write_bytes(data)
    else:
        sys.stdout.buffer.write(data)

if __name__ == "__main__":
    main()
