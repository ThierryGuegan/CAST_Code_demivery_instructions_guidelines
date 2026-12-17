"""tools/update_coverage.py and tools/check_links.py, offline."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_links  # noqa: E402
import update_coverage as uc  # noqa: E402

CAT = json.loads((ROOT / "data" / "technologies.json").read_text("utf-8"))


def coverage_from_catalogue():
    """Coverage data that matches the catalogue exactly."""
    group = {v: k for k, v in uc.GROUP_TECH.items()}
    cov = {}
    for t in CAT["technologies"]:
        if t["id"] in uc.HAND_WRITTEN or t["id"] not in group:
            continue
        for o in t.get("options", []):
            if isinstance(o["label"], str):
                cov.setdefault(group[t["id"]], []).append(
                    {"technology_name": o["label"], "categoryLocation": "Services / Business Logic",
                     "id": "com.castsoftware.x"})
    # Web is split between web, typescript and nodejs in the catalogue.
    for tid in ("web", "typescript"):
        for o in next(t for t in CAT["technologies"] if t["id"] == tid)["options"]:
            if isinstance(o["label"], str):
                cov["Web"].append({"technology_name": o["label"], "categoryLocation": "", "id": ""})
    return cov


class UpdateCoverage(unittest.TestCase):
    def test_in_sync(self):
        self.assertEqual(uc.compare(CAT, coverage_from_catalogue()), {})

    def test_added_and_removed(self):
        cov = coverage_from_catalogue()
        cov["JEE"] = [e for e in cov["JEE"] if e["technology_name"] != "Spring Boot"]
        cov["JEE"].append({"technology_name": "Brand New Framework",
                           "categoryLocation": "Services / Data / REST Services",
                           "id": "com.castsoftware.newfw"})
        rep = uc.compare(CAT, cov)
        self.assertEqual([a["name"] for a in rep["jee"]["added"]], ["Brand New Framework"])
        self.assertEqual(rep["jee"]["added"][0]["cat"], "api")
        self.assertEqual([r["id"] for r in rep["jee"]["removed"]], ["spring-boot"])

        cat = copy.deepcopy(CAT)
        sitemap = "<urlset><url><loc>https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.newfw/</loc></url></urlset>"
        self.assertEqual(uc.apply(cat, rep, uc.sitemap_paths(sitemap)), 1)
        opt = next(t for t in cat["technologies"] if t["id"] == "jee")["options"][-1]
        self.assertEqual(opt, {"id": "brand-new-framework", "label": "Brand New Framework",
                               "path": "/technologies/jee/extensions/com.castsoftware.newfw/",
                               "main": True, "cat": "api"})
        # Spring Boot is reported, never deleted.
        self.assertTrue(any(o["id"] == "spring-boot" for o in
                            next(t for t in cat["technologies"] if t["id"] == "jee")["options"]))


class CheckLinks(unittest.TestCase):
    def test_collect(self):
        links = check_links.collect(CAT)
        self.assertIn(CAT["packaging_page"], links)
        anchors = links[CAT["packaging_page"]]["anchors"]
        for t in CAT["technologies"]:
            for p in t.get("packaging", []):
                self.assertIn(p[0], anchors)
        self.assertIn("/technologies/jee/expected-input/maven/", links)
        self.assertTrue(all(p.startswith("/") for p in links))


if __name__ == "__main__":
    unittest.main()
