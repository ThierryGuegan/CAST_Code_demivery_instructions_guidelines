"""guide-livraison-cast.html must be rebuilt from src/app.html and the catalogue."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Build(unittest.TestCase):
    def test_index_is_up_to_date(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "build.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_version_and_changelog(self):
        v = (ROOT / "VERSION").read_text("utf-8").strip()
        self.assertRegex(v, r"^\d+\.\d+\.\d+$")
        self.assertIn(f"## {v}", (ROOT / "CHANGELOG.md").read_text("utf-8"))
        self.assertIn(f'const VERSION = "{v}"', (ROOT / "guide-livraison-cast.html").read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()
