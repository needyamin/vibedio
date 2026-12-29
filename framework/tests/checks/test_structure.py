"""Framework layout, dated release naming, manifest, and cache hygiene checks."""
import hashlib
import json
import re
from datetime import datetime

from . import common


class StructureTests(common.FrameworkTestCase):
    def test_release_date_time_folder_naming(self):
        rel = self.release
        self.assertEqual(rel.parent.parent.name, "videos", "Releases must live under videos/YYYY-MM-DD/")
        self.assertRegex(rel.parent.name, r"^\d{4}-\d{2}-\d{2}$", "Date folder must be YYYY-MM-DD")
        datetime.strptime(rel.parent.name, "%Y-%m-%d")
        self.assertRegex(rel.name, r"^\d{4}_[A-Za-z0-9][A-Za-z0-9_-]*$", "Release folder must be HHMM_<slug>")
        datetime.strptime(rel.name[:4], "%H%M")
        self.assertEqual(rel.name[5:], self.slug, "Folder slug must match manifest slug")

    def test_manifest_and_deliverable(self):
        manifest = self.release / "manifest.json"
        self.assertTrue(manifest.exists(), "Missing manifest.json")
        data = json.loads(manifest.read_text(encoding="utf-8"))
        for key in ("release_id", "date", "time", "slug", "deliverable", "status"):
            self.assertIn(key, data, f"manifest.json missing '{key}'")
        self.assertEqual(data["date"], self.release.parent.name)
        self.assertEqual(data["time"], self.release.name[:4])
        self.assertEqual(data["slug"], self.slug)
        self.assertEqual(data["deliverable"], common.deliverable().name)
        self.assertTrue(common.deliverable().exists(), "Deliverable MP4 missing")
        self.assertGreater(common.deliverable().stat().st_size, 0)
        expected_hash = data.get("deliverable_sha256")
        if expected_hash:
            actual = hashlib.sha256(common.deliverable().read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hash, "Deliverable SHA-256 does not match manifest")

    def test_canonical_engine_and_config_present(self):
        engine = common.FRAMEWORK_DIR / "engine"
        for name in self.cfg["required_engine_files"]:
            self.assertTrue((engine / name).exists(), f"Missing canonical engine file: {name}")
            self.assertTrue((self.build / name).exists(), f"Missing release build file: {name}")
        # Validate HyperFrames sub-compositions when present on the engine
        req_comps = self.cfg.get("required_compositions", [])
        if req_comps and (engine / "compositions").exists():
            for comp in req_comps:
                self.assertTrue((engine / "compositions" / comp).exists(), f"Missing canonical composition: {comp}")
                if (self.build / "compositions").exists():
                    self.assertTrue((self.build / "compositions" / comp).exists(), f"Missing release composition: {comp}")
        for name in ("video_spec.json", "quality_rules.json"):
            cfg_path = common.CONFIG_DIR / name
            self.assertTrue(cfg_path.exists(), f"Missing config: {cfg_path}")
            with open(cfg_path, "r", encoding="utf-8") as fh:
                json.load(fh)

    def test_no_stale_cache_in_canonical_engine(self):
        engine = common.FRAMEWORK_DIR / "engine"
        stale = [p.name for p in engine.iterdir()
                 if re.match(r"^(audio|chunks|\.hyperframes|\.chrome-profile-[^/]+|line_.*\.mp3|part_.*\.mp4)$", p.name)]
        hf_audio = engine / "assets" / "audio" / "final.wav"
        if hf_audio.exists():
            stale.append("assets/audio/final.wav")
        self.assertEqual(stale, [], f"Canonical engine contains regenerable cache: {stale}")
