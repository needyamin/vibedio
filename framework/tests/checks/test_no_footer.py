"""Rule 1 (permanent, non-negotiable): NO VIDEO FOOTER OF ANY KIND."""
import re

from . import common


class NoFooterSourceTests(common.FrameworkTestCase):
    def test_visual_source_has_no_footer_renderer(self):
        cfg = self.cfg["no_footer"]
        targets = [self.build / cfg["visual_source"]]
        self.assertTrue(targets[0].exists(), f"Missing visual source: {targets[0]}")
        comp_glob = cfg.get("compositions_glob")
        if comp_glob:
            targets.extend(sorted(self.build.glob(comp_glob)))
        hits = []
        for path in targets:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(self.build)
            for pattern in cfg["source_patterns"]:
                for match in re.finditer(pattern, text, re.I):
                    line_no = text.count("\n", 0, match.start()) + 1
                    hits.append(f"{rel}:{line_no}: {match.group(0)} ({pattern})")
        self.assertEqual(hits, [], "Footer renderer / counter pattern found in visual source: " + "; ".join(hits))

    def test_no_footer_text_in_timings_or_transcript(self):
        footer_phrases = ["01 / 11", "ANSNEW TECH. ·", "progress bar", "slide number"]
        for name in ("timings.js", "transcript.txt"):
            path = self.build / name
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            for phrase in footer_phrases:
                self.assertNotIn(phrase, text, f"Footer-like phrase '{phrase}' found in {name}")


class NoFooterFrameTests(common.FrameworkTestCase):
    def _check_bottom_band(self, source, seconds=None):
        cfg = self.cfg["no_footer"]
        width, height = self.prof["resolution"]["width"], self.prof["resolution"]["height"]
        raw = common.decode_frame_rgb(source, seconds, width, height)
        count = common.bright_pixels_in_bottom_band(raw, cfg["bottom_band_px"], cfg["bright_pixel_threshold"], width, height)
        label = f"{source.name}" + (f" @ {seconds}s" if seconds is not None else "")
        self.assertLessEqual(
            count, cfg["max_bright_pixels"],
            f"Bottom {cfg['bottom_band_px']}px band of {label} has {count} bright pixels "
            f"(limit {cfg['max_bright_pixels']}) — possible footer, counter, divider or progress bar"
        )

    def test_preview_frames_bottom_band_clean(self):
        cfg = self.cfg["no_footer"]
        frames = sorted(self.release.glob(cfg["preview_glob"]))
        self.assertTrue(frames, f"No preview frames found using {cfg['preview_glob']} in {self.release}")
        for frame in frames:
            with self.subTest(frame=frame.name):
                self._check_bottom_band(frame)

    def test_final_mp4_frames_bottom_band_clean(self):
        if common.CTX.get("quick"):
            self.skipTest("quick mode: MP4 frame sampling skipped")
        deliverable = common.deliverable()
        self.assertTrue(deliverable.exists(), f"Missing deliverable MP4: {deliverable}")
        for seconds in self.cfg["no_footer"]["mp4_sample_times_seconds"]:
            with self.subTest(seconds=seconds):
                self._check_bottom_band(deliverable, seconds)
