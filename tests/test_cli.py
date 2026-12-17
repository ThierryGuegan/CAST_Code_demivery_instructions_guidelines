"""tools/cast_delivery.py end to end."""
import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "tools" / "cast_delivery.py"
SAMPLE = ["--select", "jee:maven+web,db,spring-boot,hibernate", "--select", "mainframe:zos+cics,db2",
          "--select", "sql", "--select", "pb", "--not-covered", "Delphi / Pascal", "--client", "ACME"]


def run(*args, ok=True):
    r = subprocess.run([sys.executable, str(CLI), *args], capture_output=True)
    if ok and r.returncode:
        raise AssertionError(r.stderr.decode())
    return r


class Cli(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_list(self):
        out = run("--list").stdout.decode()
        self.assertIn("jee", out)
        self.assertIn("--not-covered", out)
        self.assertIn("spring-boot", run("--list-options", "jee", "--lang", "en").stdout.decode())

    def test_errors(self):
        self.assertEqual(run(ok=False).returncode, 2)
        self.assertEqual(run("--select", "nope", ok=False).returncode, 2)
        self.assertEqual(run("--select", "jee+nope", ok=False).returncode, 2)
        self.assertEqual(run("--select", "jee", "--tech-note", "x", ok=False).returncode, 2)

    def test_markdown_fr(self):
        md = run(*SAMPLE, "--note", "Livraison fin janvier", "--tech-note", "jee=JDK 17").stdout.decode()
        self.assertTrue(md.startswith("# "))
        for s in ["ACME", "CAST Imaging (V3)", "Livraison fin janvier", "JDK 17", "Spring Boot",
                  "/imaging/onboard/packaging-instructions/#", "Delphi / Pascal", "Généré le"]:
            self.assertIn(s, md)
        self.assertNotIn("](None", md)

    def test_markdown_en(self):
        md = run(*SAMPLE, "--lang", "en").stdout.decode()
        self.assertIn("Generated on", md)
        self.assertIn("Questions", md)

    def test_2022_guidance_only_when_nothing_else(self):
        md = run(*SAMPLE).stdout.decode()
        self.assertIn("CAST Imaging (V3)", md)
        self.assertNotIn("CAST AIP (V2)", md)
        # Mainframe has current guidance: no 2022 block. PowerBuilder has only the 2022 one: kept.
        self.assertEqual(md.count("AIP V2, 2022"), 1)
        self.assertEqual(run(*SAMPLE, "--product", "v2", ok=False).returncode, 2)

    def test_answers_to_general_questions(self):
        q = run(*SAMPLE, "--format", "questions", "--answers", "Git interne\nContact : J. Martin").stdout.decode()
        general = q.split("## Questions générales")[1].split("\n## ")[0]
        self.assertIn("**Réponse aux questions :**\n\n> Git interne\n> Contact : J. Martin", general)
        md = run(*SAMPLE, "--answers", "Git interne").stdout.decode()
        self.assertIn("> Git interne", md.split("## Questions générales")[1].split("\n## ")[0])

    def test_linked_sapui5(self):
        for spec in ("sap-ui5", "web+sapui5"):
            sel = json.loads(run("--select", spec, "--format", "json").stdout)["selection"]
            self.assertIn("sap-ui5", sel, spec)
            self.assertIn("sapui5", sel["web"]["opts"], spec)

    def test_questions(self):
        q = run(*SAMPLE, "--format", "questions").stdout.decode()
        self.assertIn("Java / JEE", q)
        self.assertGreaterEqual(q.count("\n- "), 12)
        self.assertIn("Questions", q.splitlines()[0])

    def test_pdf(self):
        out = self.dir / "r.pdf"
        run(*SAMPLE, "-o", str(out))
        data = out.read_bytes()
        self.assertTrue(data.startswith(b"%PDF-"))
        self.assertIn(b"%%EOF", data[-32:])
        self.assertIn(b"/Count", data)

    def test_zip(self):
        out = self.dir / "r.zip"
        run(*SAMPLE, "-o", str(out))
        with zipfile.ZipFile(out) as z:
            self.assertIsNone(z.testzip())
            names = z.namelist()
        root = names[0].split("/")[0]
        self.assertTrue(root.startswith("livraison-cast-acme"))
        for f in ["README.md", "LIVRAISON.md", "QUESTIONS.md", "jee/README.md", "mainframe/README.md"]:
            self.assertIn(f"{root}/{f}", names)
        self.assertTrue(any("/autres-" in n for n in names))

    def test_json_round_trip(self):
        sel = self.dir / "sel.json"
        run(*SAMPLE, "--answers", "Accès VPN ?", "--tech-note", "jee=JDK 17", "-o", str(sel))
        d = json.loads(sel.read_text("utf-8"))
        self.assertEqual(d["tool"], "cast-delivery-guide")
        self.assertEqual(d["answers"], "Accès VPN ?")
        self.assertNotIn("product", d)
        self.assertEqual(d["selection"]["jee"]["route"], "maven")
        direct = run(*SAMPLE, "--answers", "Accès VPN ?", "--tech-note", "jee=JDK 17").stdout
        self.assertEqual(run("--from", str(sel)).stdout, direct)

    def test_bad_selection_file(self):
        bad = self.dir / "bad.json"
        bad.write_text('{"a": 1}', "utf-8")
        self.assertEqual(run("--from", str(bad), ok=False).returncode, 2)


if __name__ == "__main__":
    unittest.main()
