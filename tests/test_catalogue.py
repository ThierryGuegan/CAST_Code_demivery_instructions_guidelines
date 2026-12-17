"""Integrity of data/technologies.json."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAT = json.loads((ROOT / "data" / "technologies.json").read_text("utf-8"))
TECHS = {t["id"]: t for t in CAT["technologies"]}
CATS = {c["id"] for c in CAT["option_categories"]}


def bilingual(x):
    return isinstance(x, str) and x.strip() or (
        isinstance(x, dict) and x.get("fr", "").strip() and x.get("en", "").strip())


class Catalogue(unittest.TestCase):
    def test_unique_technology_ids(self):
        ids = [t["id"] for t in CAT["technologies"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_technology_fields(self):
        for t in CAT["technologies"]:
            with self.subTest(t=t["id"]):
                self.assertTrue(bilingual(t["name"]))
                self.assertTrue(t.get("docs") or t.get("legacy"), "no documentation at all")
                # No packaging nor legacy section is allowed (cloud, Go): the guide then
                # points to the general packaging page, so the docs must exist.
                if not (t.get("packaging") or t.get("legacy")):
                    self.assertTrue(t.get("docs"))

    def test_unique_option_and_route_ids(self):
        for t in CAT["technologies"]:
            with self.subTest(t=t["id"]):
                o = [x["id"] for x in t.get("options", [])]
                r = [x["id"] for x in t.get("routes", [])]
                self.assertEqual(len(o), len(set(o)))
                self.assertEqual(len(r), len(set(r)))
                if r:
                    self.assertLessEqual(sum(1 for x in t["routes"] if x.get("default")), 1)

    def test_option_categories(self):
        for t in CAT["technologies"]:
            for o in t.get("options", []):
                with self.subTest(t=t["id"], o=o["id"]):
                    self.assertTrue(bilingual(o["label"]))
                    if "cat" in o:
                        self.assertIn(o["cat"], CATS)

    def test_paths(self):
        def check(p, where):
            with self.subTest(where=where):
                self.assertTrue(p.startswith("/") and p.endswith("/"), p)
        check(CAT["packaging_page"], "packaging_page")
        check(CAT["legacy_page"]["path"], "legacy_page")
        for t in CAT["technologies"]:
            for d in t.get("docs", []):
                check(d[2], t["id"])
                self.assertIn(d[0], dict(CAT["doc_types"]) if isinstance(CAT["doc_types"], list) else CAT["doc_types"])
            for r in t.get("routes", []):
                check(r["path"], f"{t['id']} route {r['id']}")
            for o in t.get("options", []):
                if "path" in o:
                    check(o["path"], f"{t['id']} option {o['id']}")

    def test_conditions_refer_to_existing_items(self):
        for t in CAT["technologies"]:
            opts = {o["id"] for o in t.get("options", [])}
            routes = {r["id"] for r in t.get("routes", [])}
            conds = [c for p in t.get("packaging", []) for c in p[1]]
            conds += [c for r in t.get("routes", []) for s in r["sections"] for c in s[2]]
            for c in conds:
                with self.subTest(t=t["id"], cond=c):
                    if c.startswith("@"):
                        self.assertIn(c[1:], TECHS)
                    elif c.startswith("#"):
                        self.assertIn(c[1:], opts)
                    elif c.startswith("route:"):
                        self.assertIn(c[6:], routes)
                    else:
                        self.fail("unknown condition syntax")

    def test_linked(self):
        for g in CAT.get("linked", []):
            self.assertGreaterEqual(len(g), 2)
            for r in g:
                with self.subTest(ref=r):
                    tid, _, opt = r.partition("#")
                    self.assertIn(tid, TECHS)
                    if opt:
                        self.assertIn(opt, {o["id"] for o in TECHS[tid].get("options", [])})

    def test_questions(self):
        self.assertGreaterEqual(len(CAT["general_questions"]), 3)
        for q in CAT["general_questions"]:
            self.assertTrue(bilingual(q))
        for t in CAT["technologies"]:
            with self.subTest(t=t["id"]):
                self.assertTrue(t.get("questions"), "no interview question")
                for q in t["questions"]:
                    self.assertTrue(isinstance(q, dict) and bilingual(q), q)

    def test_not_covered_groups(self):
        names = [i for g in CAT["not_covered"] for i in g["items"]]
        self.assertEqual(len(names), len(set(names)))
        for g in CAT["not_covered"]:
            self.assertTrue(bilingual(g["name"]))

    def test_legacy_sections(self):
        for t in CAT["technologies"]:
            if t.get("legacy"):
                with self.subTest(t=t["id"]):
                    self.assertTrue(t.get("legacy") and t["legacy"][0])


if __name__ == "__main__":
    unittest.main()
