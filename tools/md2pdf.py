#!/usr/bin/env python3
"""Convertit le Markdown produit par cast_delivery.py en PDF A4, sans dépendance.
Converts the Markdown written by cast_delivery.py to an A4 PDF, with no dependency.

    python3 tools/md2pdf.py rapport.md -o rapport.pdf

Polices PDF standard (Helvetica, encodage WinAnsi) : texte sélectionnable, liens cliquables,
numéros de page. Même mise en page que l'export PDF de la page web.
"""
import argparse
import datetime
import re
import sys
import zlib
from pathlib import Path

# Largeurs Helvetica / Helvetica-Bold (1/1000 em), caractères WinAnsi 32 à 255 (métriques Adobe standard).
_W_REG = (
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556,
    1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556,
    333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
    556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584, 761,
    556, 0, 222, 556, 333, 1000, 556, 556, 333, 1000, 667, 333, 1000, 0, 611, 0,
    0, 222, 222, 333, 333, 350, 556, 1000, 333, 1000, 500, 333, 944, 0, 500, 667,
    278, 333, 556, 556, 556, 556, 260, 556, 333, 737, 370, 556, 584, 333, 737, 333,
    400, 584, 333, 333, 333, 556, 537, 278, 333, 333, 365, 556, 834, 834, 834, 611,
    667, 667, 667, 667, 667, 667, 1000, 722, 667, 667, 667, 667, 278, 278, 278, 278,
    722, 722, 778, 778, 778, 778, 778, 584, 778, 722, 722, 722, 722, 667, 667, 611,
    556, 556, 556, 556, 556, 556, 889, 500, 556, 556, 556, 556, 278, 278, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 584, 611, 556, 556, 556, 556, 500, 556, 500,
)
_W_BOLD = (
    278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611,
    975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778,
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556,
    333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611,
    611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584, 761,
    556, 0, 278, 556, 500, 1000, 556, 556, 333, 1000, 667, 333, 1000, 0, 611, 0,
    0, 278, 278, 500, 500, 350, 556, 1000, 333, 1000, 556, 333, 944, 0, 500, 667,
    278, 333, 556, 556, 556, 556, 280, 556, 333, 737, 370, 556, 584, 333, 737, 333,
    400, 584, 333, 333, 333, 611, 556, 278, 333, 333, 365, 556, 834, 834, 834, 611,
    722, 722, 722, 722, 722, 722, 1000, 722, 667, 667, 667, 667, 278, 278, 278, 278,
    722, 722, 778, 778, 778, 778, 778, 584, 778, 722, 722, 722, 722, 667, 667, 611,
    556, 556, 556, 556, 556, 556, 889, 556, 556, 556, 556, 556, 278, 278, 278, 278,
    611, 611, 611, 611, 611, 611, 611, 584, 611, 611, 611, 611, 611, 556, 611, 556,
)

PW, PH, M = 595.28, 841.89, 48.0
W = PW - 2 * M
INK, MUTE, TEAL, CLARET, LINE = (26, 24, 23), (91, 83, 80), (13, 118, 128), (153, 15, 61), (233, 199, 189)
FONTS = {(False, False): "F1", (True, False): "F2", (False, True): "F3", (True, True): "F4"}
BASEFONTS = ["Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique"]
_REPL = {"→": "->", "≥": ">=", "\u202f": " ", "\u2009": " "}


def safe(s):
    s = "".join(_REPL.get(c, c) for c in s)
    return s.encode("cp1252", errors="replace").decode("cp1252")


def width(s, size, bold=False):
    w = _W_BOLD if bold else _W_REG
    return sum(w[b - 32] if 32 <= b <= 255 else 500 for b in s.encode("cp1252", errors="replace")) * size / 1000


def _pdfstr(s):
    b = s.encode("cp1252", errors="replace")
    return "(" + b.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)").decode("latin-1") + ")"


def inline(s, bold=False):
    """Segments (texte, gras, url) d'une ligne Markdown : **gras**, [texte](url), URL nue."""
    out, i = [], 0
    for m in re.finditer(r"\*\*(.+?)\*\*|\[([^\]]+)\]\((https?:[^)\s]+)\)|(https?://[^\s)]+)", s):
        if m.start() > i:
            out.append((s[i:m.start()], bold, None))
        if m.group(1) is not None:
            out += inline(m.group(1), True)
        elif m.group(2):
            out.append((m.group(2), bold, m.group(3)))
        else:
            out.append((m.group(4), bold, m.group(4)))
        i = m.end()
    if i < len(s):
        out.append((s[i:], bold, None))
    return out


class Doc:
    def __init__(self):
        self.pages, self.y = [], M
        self.new_page()

    def new_page(self):
        self.pages.append({"ops": [], "links": []})
        self.y = M

    def need(self, h):
        if self.y + h > PH - M:
            self.new_page()

    def text(self, s, x, y, size, bold=False, italic=False, color=INK, url=None):
        """Écrit s ; y = ligne de base mesurée depuis le haut de la page."""
        r, g, b = (c / 255 for c in color)
        self.pages[-1]["ops"].append(f"BT /{FONTS[bold, italic]} {size:g} Tf {r:.3f} {g:.3f} {b:.3f} rg {x:.2f} {PH - y:.2f} Td {_pdfstr(s)} Tj ET")
        if url:
            w = width(s, size, bold)
            self.pages[-1]["links"].append((x, PH - y - size * 0.25, x + w, PH - y + size * 0.85, url))

    def line(self, x1, y1, x2, y2, color, lw=0.2):
        r, g, b = (c / 255 for c in color)
        self.pages[-1]["ops"].append(f"{r:.3f} {g:.3f} {b:.3f} RG {lw:g} w {x1:.2f} {PH - y1:.2f} m {x2:.2f} {PH - y2:.2f} l S")

    def rect(self, x, y, w, h, color):
        r, g, b = (c / 255 for c in color)
        self.pages[-1]["ops"].append(f"{r:.3f} {g:.3f} {b:.3f} rg {x:.2f} {PH - y - h:.2f} {w:.2f} {h:.2f} re f")

    def flow(self, segs, x, w, size, bold=False, italic=False, color=INK):
        """Paragraphe avec retour à la ligne automatique ; les liens restent cliquables."""
        lh = size * 1.4
        self.need(lh)
        cx, sp = x, False

        def nl():
            nonlocal cx
            cx = x
            self.y += lh
            self.need(lh)

        for t0, b0, url in segs:
            b = b0 or bold
            for t in re.split(r"(\s+)", safe(t0)):
                if not t:
                    continue
                if t.isspace():
                    sp = True
                    continue
                tw = width(t, size, b)
                if sp and cx > x:
                    sw = width(" ", size, b)
                    if cx + sw + tw > x + w:
                        nl()
                    else:
                        t, tw = " " + t, tw + sw
                elif cx + tw > x + w and cx > x:
                    nl()
                sp = False
                while tw > w:
                    n = len(t)
                    while n > 1 and width(t[:n], size, b) > w:
                        n -= 1
                    self.text(t[:n], cx, self.y + size, size, b, italic, TEAL if url else color, url)
                    nl()
                    t = t[n:]
                    tw = width(t, size, b)
                self.text(t, cx, self.y + size, size, b, italic, TEAL if url else color, url)
                cx += tw
        self.y += lh

    def wrap(self, s, w, size, bold=False):
        lines, cur = [], ""
        for word in safe(s).split():
            cand = (cur + " " + word).strip()
            if cur and width(cand, size, bold) > w:
                lines.append(cur)
                cur = word
            else:
                cur = cand
        return lines + ([cur] if cur else [])

    def table(self, rows):
        cw = [f * W for f in (0.36, 0.2, 0.44)]
        pad, size = 4, 8.5
        lh = size * 1.3
        for ri, r in enumerate(rows):
            bold = ri == 0
            cells = [self.wrap(c, cw[i] - 2 * pad, size, bold) for i, c in enumerate(r[:3])]
            h = max(1, *(len(c) for c in cells)) * lh + 2 * pad
            self.need(h)
            if ri == 0:
                self.rect(M, self.y, W, h, LINE)
            self.line(M, self.y + h, M + W, self.y + h, LINE)
            x = M
            for i, c in enumerate(cells):
                for k, s in enumerate(c):
                    self.text(s, x + pad, self.y + pad + size + k * lh, size, bold)
                x += cw[i]
            self.y += h
        self.y += 6

    def render(self, md, lang="fr", footer=None):
        lines = md.split("\n")
        title, k = "", 0
        while k < len(lines):
            s = lines[k]
            if s.startswith("|"):
                rows = []
                while k < len(lines) and lines[k].startswith("|"):
                    if not re.fullmatch(r"\|[-| ]+\|", lines[k]):
                        rows.append([c.strip() for c in lines[k][1:-1].split(" | ")])
                    k += 1
                self.table(rows)
                continue
            if s.startswith("# "):
                title = s[2:]
                self.flow([(title, True, None)], M, W, 20, color=CLARET)
                d = datetime.date.today()
                label = f"Généré le {d:%d/%m/%Y} · " if lang == "fr" else f"Generated on {d:%d/%m/%Y} · "
                self.flow([(label, False, None), ("doc.castsoftware.com", False, "https://doc.castsoftware.com")], M, W, 9, color=MUTE)
                self.y += 6
            elif s.startswith("## "):
                self.y += 10
                self.need(60)
                self.flow([(s[3:], True, None)], M, W, 14, color=TEAL)
                self.line(M, self.y, M + W, self.y, TEAL, 0.8)
                self.y += 6
            elif s.startswith("- "):
                self.need(14)
                self.text("•", M + 2, self.y + 10, 10, True, color=CLARET)
                self.flow(inline(s[2:]), M + 14, W - 14, 10)
            elif s.startswith("> "):
                self.flow(inline(s[2:]), M + 10, W - 10, 9.5, italic=True, color=MUTE)
            elif len(s) > 1 and s.startswith("_") and s.endswith("_"):
                self.flow(inline(s[1:-1]), M, W, 9, italic=True, color=MUTE)
            elif not s.strip():
                self.y += 4
            else:
                self.flow(inline(s), M, W, 10)
            k += 1
        n = len(self.pages)
        for i, p in enumerate(self.pages, 1):
            r, g, b = (c / 255 for c in MUTE)
            num = f"{i} / {n}"
            p["ops"].append(f"BT /F1 8 Tf {r:.3f} {g:.3f} {b:.3f} rg {M:.2f} 24 Td {_pdfstr(safe(footer or title))} Tj ET")
            p["ops"].append(f"BT /F1 8 Tf {r:.3f} {g:.3f} {b:.3f} rg {PW - M - width(num, 8):.2f} 24 Td {_pdfstr(num)} Tj ET")
        return self

    def output(self, title=""):
        objs = []  # contenu des objets, numérotés à partir de 1

        def add(body):
            objs.append(body)
            return len(objs)

        font_ids = [add(f"<< /Type /Font /Subtype /Type1 /BaseFont /{f} /Encoding /WinAnsiEncoding >>".encode()) for f in BASEFONTS]
        pages_id = add(b"")  # rempli plus bas
        kids = []
        res = "<< /Font << " + " ".join(f"/F{i + 1} {fid} 0 R" for i, fid in enumerate(font_ids)) + " >> >>"
        for p in self.pages:
            data = zlib.compress("\n".join(p["ops"]).encode("latin-1"))
            cid = add(f"<< /Length {len(data)} /Filter /FlateDecode >>\nstream\n".encode() + data + b"\nendstream")
            annots = [add(f"<< /Type /Annot /Subtype /Link /Rect [{x1:.2f} {y1:.2f} {x2:.2f} {y2:.2f}] /Border [0 0 0] "
                          f"/A << /S /URI /URI {_pdfstr(u)} >> >>".encode()) for x1, y1, x2, y2, u in p["links"]]
            ann = f" /Annots [{' '.join(f'{a} 0 R' for a in annots)}]" if annots else ""
            kids.append(add(f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PW} {PH}] /Resources {res} /Contents {cid} 0 R{ann} >>".encode()))
        objs[pages_id - 1] = f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>".encode()
        cat = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode())
        info = add(f"<< /Title <{(chr(0xFEFF) + title).encode('utf-16-be').hex().upper()}> /Producer (cast_delivery.py) >>".encode())
        out, offs = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"), []
        for i, body in enumerate(objs, 1):
            offs.append(len(out))
            out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
        xref = len(out)
        out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
        out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
        out += f"trailer\n<< /Size {len(objs) + 1} /Root {cat} 0 R /Info {info} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
        return bytes(out)


def md_to_pdf(md, lang="fr", footer=None):
    """footer : texte du pied de page (par défaut, le titre du document)."""
    title = next((s[2:] for s in md.split("\n") if s.startswith("# ")), "")
    return Doc().render(md, lang, footer).output(footer or title)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("markdown", help="fichier Markdown (- = entrée standard)")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--lang", choices=["fr", "en"], default="fr")
    a = ap.parse_args()
    md = sys.stdin.read() if a.markdown == "-" else Path(a.markdown).read_text(encoding="utf-8")
    Path(a.output).write_bytes(md_to_pdf(md, a.lang))


if __name__ == "__main__":
    main()
