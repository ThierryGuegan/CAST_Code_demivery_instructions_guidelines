"""tools/md2pdf.py: a valid PDF with no dependency."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from md2pdf import md_to_pdf  # noqa: E402

MD = """# Guide de livraison — ACME

Généré le 17 décembre 2026 · **gras** et [lien](https://doc.castsoftware.com/)

| Technologie | Route |
|---|---|
| Java / JEE | Maven |

## Section

- élément €, « guillemets »
""" + "".join(f"- ligne {i} " + "texte long " * 20 + "\n" for i in range(80))


class Md2Pdf(unittest.TestCase):
    def test_structure(self):
        pdf = md_to_pdf(MD, "fr", "Pied de page")
        self.assertTrue(pdf.startswith(b"%PDF-1."))
        self.assertTrue(pdf.rstrip().endswith(b"%%EOF"))
        xref = int(re.search(rb"startxref\s+(\d+)", pdf).group(1))
        self.assertEqual(pdf[xref:xref + 4], b"xref")
        pages = int(re.search(rb"/Count (\d+)", pdf).group(1))
        self.assertGreaterEqual(pages, 2)
        self.assertIn(b"/URI (https://doc.castsoftware.com/)", pdf)

    def test_unicode_title(self):
        pdf = md_to_pdf(MD, "fr")
        title = "Guide de livraison — ACME".encode("utf-16-be").hex().upper()
        self.assertIn(("<FEFF" + title + ">").encode(), pdf.upper())


if __name__ == "__main__":
    unittest.main()
