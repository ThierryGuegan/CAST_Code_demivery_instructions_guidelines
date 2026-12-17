#!/usr/bin/env python3
"""Génère index.html (page autonome) à partir de src/app.html et data/technologies.json.
À relancer après chaque modification du catalogue."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
catalog = json.loads((ROOT / "data/technologies.json").read_text(encoding="utf-8"))
payload = json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
html = (ROOT / "src/app.html").read_text(encoding="utf-8").replace("/*__CATALOG__*/null", payload).replace("/*__VERSION__*/'dev'", json.dumps(version))
(ROOT / "index.html").write_text(html, encoding="utf-8")
print(f"index.html généré (v{version}, {len(html) // 1024} Ko, {len(catalog['technologies'])} technologies)")
