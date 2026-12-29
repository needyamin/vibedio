"""Timing, scene alignment, and narration cache checks."""
import wave

from . import common


class TimingTests(common.FrameworkTestCase):
    def test_timings_manifest_consistency(self):
        cfg = self.cfg["timing"]
        t = common.timings_data()
        slides = t["slides"]
        self.assertEqual(len(slides), cfg["expected_scene_count"])
        self.assertEqual([s["id"] for s in slides], cfg["expected_scene_ids"])
        self.assertAlmostEqual(t["duration"], self.prof["duration_seconds"], delta=cfg["duration_tolerance_seconds"])
        self.assertEqual(t["fps"], self.prof["fps"])
        self.assertEqual(t["totalFrames"], self.prof["total_frames"])
        cursor = 0.0
        for s in slides:
            self.assertAlmostEqual(s["start"], cursor, delta=0.002, msg=f"Scene gap before {s['id']}")
            self.assertGreater(s["end"], s["start"])
            self.assertGreaterEqual(s["speechStart"], s["start"])
            self.assertLess(s["speechStart"], s["end"], msg=f"Speech starts after scene end: {s['id']}")
            cursor = s["end"]
        self.assertAlmostEqual(cursor, t["duration"], delta=0.002)

    def test_narration_windows_within_scenes(self):
        t = common.timings_data()
        audio_dir = self.build / "audio"
        for i, s in enumerate(t["slides"]):
            wav = audio_dir / f"line_{i:02d}.wav"
            if not wav.exists():
                self.skipTest(f"Narration cache not present ({wav.name}); run audio.py to generate")
            with wave.open(str(wav), "rb") as fh:
                dur = fh.getnframes() / fh.getframerate()
            self.assertLessEqual(
                s["speechStart"] + dur, s["end"] + 0.05,
                f"Narration for scene {s['id']} ends at {s['speechStart'] + dur:.2f}s, past scene end {s['end']:.2f}s"
            )

    def test_final_wav_spec(self):
        final_wav = self.build / "audio" / "final.wav"
        if not final_wav.exists():
            self.skipTest("audio/final.wav not present; run audio.py to generate")
        with wave.open(str(final_wav), "rb") as fh:
            self.assertEqual(fh.getnchannels(), self.prof["audio"]["channels"])
            self.assertEqual(fh.getframerate(), self.prof["audio"]["sample_rate"])
            self.assertAlmostEqual(
                fh.getnframes() / fh.getframerate(), self.prof["duration_seconds"],
                delta=self.cfg["timing"]["duration_tolerance_seconds"]
            )
