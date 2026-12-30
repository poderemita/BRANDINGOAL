import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "brandkit.py"
SPEC = importlib.util.spec_from_file_location("brandkit", SCRIPT)
BRANDKIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BRANDKIT)


class SVGReadinessTests(unittest.TestCase):
    def make_manifest(self, folder: Path, svg: str) -> Path:
        (folder / "logo.svg").write_text(svg, encoding="utf-8")
        manifest = {
            "schema_version": 1,
            "project": "test",
            "assets": [{
                "path": "logo.svg", "platform": "website", "placement": "icon",
                "format": "SVG", "aspect_ratio": [1, 1], "max_bytes": 4000,
                "transparent_background": False,
                "specification": {"source_url": "https://example.test/spec", "checked_at": "2026-10-31", "source_type": "official"},
                "visual_review": {"status": "PASS", "reviewer": "reviewer", "checked_at": "2026-10-31"}
            }]
        }
        path = folder / "manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return path

    def test_embedded_image_is_not_accepted_as_clean_vector_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = self.make_manifest(folder, '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><image href="photo.png"/></svg>')
            report = BRANDKIT.audit(path)
            checks = {row["rule"]: row["status"] for row in report["assets"][0]["checks"]}
            self.assertEqual(checks["svg.vector_source"], "NEEDS_CORRECTION")
            self.assertEqual(report["overall_readiness"], "NEEDS_CORRECTION")

    def test_svg_dimensions_and_transparency_remain_unverified(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = self.make_manifest(folder, '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4"/></svg>')
            report = BRANDKIT.audit(path)
            checks = {row["rule"]: row["status"] for row in report["assets"][0]["checks"]}
            self.assertEqual(checks["dimensions"], "UNVERIFIED")
            self.assertEqual(checks["transparency.alpha_channel"], "UNVERIFIED")
            self.assertEqual(report["overall_readiness"], "UNVERIFIED")


class IconTests(unittest.TestCase):
    def test_required_frames(self):
        path = SCRIPT.parents[1] / "assets" / "manifest.json"
        for edge, expected in [(16, "PASS"), (24, "NEEDS_CORRECTION")]:
            item = dict(path="icon.ico", format="ICO", ico_sizes=[edge])
            result = BRANDKIT.check_asset(item, path, set(BRANDKIT.load_config()["scope"]["formats"]))
            checks = {row["rule"]: row["status"] for row in result["checks"]}
            self.assertEqual(checks["ico.frames"], expected)


if __name__ == "__main__":
    unittest.main()
