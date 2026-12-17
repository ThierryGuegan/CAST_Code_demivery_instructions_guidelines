#!/usr/bin/env python3
"""Génère guide-livraison-cast.html (page autonome) à partir de src/app.html et data/technologies.json.
À relancer après chaque modification du catalogue.

    python3 tools/build.py           # écrit guide-livraison-cast.html
    python3 tools/build.py --check   # vérifie que guide-livraison-cast.html est à jour (code 1 sinon)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def render():
    catalog = json.loads((ROOT / "data/technologies.json").read_text(encoding="utf-8"))
    payload = json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    html = (ROOT / "src/app.html").read_text(encoding="utf-8").replace("/*__CATALOG__*/null", payload).replace("/*__VERSION__*/'dev'", json.dumps(version))
    return html, version, len(catalog["technologies"])


def main(argv):
    html, version, n = render()
    out = ROOT / "guide-livraison-cast.html"
    if "--check" in argv:
        if not out.exists() or out.read_text(encoding="utf-8") != html:
            print("guide-livraison-cast.html n'est pas à jour : lancer python3 tools/build.py")
            return 1
        print(f"guide-livraison-cast.html à jour (v{version})")
        return 0
    out.write_text(html, encoding="utf-8")
    print(f"guide-livraison-cast.html généré (v{version}, {len(html) // 1024} Ko, {n} technologies)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
