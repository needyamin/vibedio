"""Media specification checks via ffprobe / ffmpeg."""
import re
import subprocess

from . import common


class MediaSpecTests(common.FrameworkTestCase):
    def setUp(self):
        self.deliverable = common.deliverable()
        self.assertTrue(self.deliverable.exists(), f"Missing deliverable MP4: {self.deliverable}")
        self.info = common.probe(self.deliverable)

    def _stream(self, codec_type):
        for s in self.info["streams"]:
            if s.get("codec_type") == codec_type:
                return s
        self.fail(f"No {codec_type} stream in {self.deliverable.name}")

    def test_video_stream_spec(self):
        cfg = self.cfg["media_spec"]
        v = self._stream("video")
        self.assertEqual(v["codec_name"], cfg["video_codec"])
        self.assertEqual(v["width"], cfg["width"])
        self.assertEqual(v["height"], cfg["height"])
        self.assertEqual(v["r_frame_rate"], f"{cfg['fps']}/1")
        self.assertIn(v.get("pix_fmt"), cfg.get("allowed_pix_fmts", ["yuv420p"]))
        self.assertAlmostEqual(
            float(self.info["format"]["duration"]), cfg["duration_seconds"],
            delta=cfg["duration_tolerance_seconds"]
        )

    def test_audio_stream_spec(self):
        cfg = self.cfg["media_spec"]
        a = self._stream("audio")
        self.assertEqual(a["codec_name"], cfg["audio_codec"])
        self.assertEqual(int(a["sample_rate"]), cfg["sample_rate"])
        self.assertEqual(int(a["channels"]), cfg["channels"])

    def test_decoded_frame_count(self):
        if common.CTX.get("quick"):
            self.skipTest("quick mode: full frame count skipped")
        expected = self.cfg["media_spec"]["total_frames"]
        out = subprocess.check_output(
            [common.ffprobe(), "-v", "error", "-count_frames", "-select_streams", "v:0",
             "-show_entries", "stream=nb_read_frames", "-of", "default=nw=1:nk=1", str(self.deliverable)],
            text=True
        ).strip()
        self.assertEqual(int(out), expected, f"Decoded frame count {out} != expected {expected}")

    def test_audio_levels_no_silence_or_clipping(self):
        if common.CTX.get("quick"):
            self.skipTest("quick mode: audio level analysis skipped")
        out = subprocess.check_output(
            [common.ffmpeg(), "-v", "info", "-i", str(self.deliverable), "-vn",
             "-af", "volumedetect", "-f", "null", "-"],
            text=True, encoding="utf-8", errors="replace", stderr=subprocess.STDOUT
        )
        mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", out)
        peak = re.search(r"max_volume:\s*([-\d.]+)\s*dB", out)
        self.assertIsNotNone(mean, "volumedetect did not report mean_volume")
        self.assertIsNotNone(peak, "volumedetect did not report max_volume")
        self.assertGreater(float(mean.group(1)), -60.0, "Audio appears silent")
        self.assertLessEqual(float(peak.group(1)), 0.0, "Audio is clipping")
