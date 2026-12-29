"""Plain-language copy policy: no technical specs, versions, or named comparisons."""
import re

from . import common


class CopyPolicyTests(common.FrameworkTestCase):
    def _copy_streams(self):
        streams = {}
        cfg = self.cfg["banned_copy"]
        paths = [self.build / rel for rel in cfg["scan_files"]]
        for pattern in cfg.get("scan_globs", []):
            paths.extend(sorted(self.build.glob(pattern)))
        for path in paths:
            if not path.exists():
                continue
            rel = str(path.relative_to(self.build)).replace("\\", "/")
            text = path.read_text(encoding="utf-8")
            if path.suffix == ".html":
                # Check both visible DOM text and JS string literals (for Canvas/HyperFrames copy)
                vis = common.html_visible_text(text)
                if "data-composition-variables" in text:
                    m = re.search(r"data-composition-variables='(.*?)'", text, re.S)
                    if m:
                        vis += "\n" + m.group(1)
                streams[rel] = vis + "\n" + common.string_literals(text)
            elif path.name == "audio.py":
                streams[rel] = common.scenes_block(text) or text
            else:
                streams[rel] = text
        return streams

    def test_no_banned_technical_terms(self):
        cfg = self.cfg["banned_copy"]
        patterns = [(p, re.compile(p, re.I)) for p in cfg["case_insensitive_patterns"]]
        patterns += [(p, re.compile(p)) for p in cfg["case_sensitive_patterns"]]
        hits = []
        for rel, text in self._copy_streams().items():
            for pattern, rx in patterns:
                for m in rx.finditer(text):
                    hits.append(f"{rel}: '{m.group(0)}' ({pattern})")
        self.assertEqual(hits, [], "Banned technical / version / benchmark copy found: " + "; ".join(hits[:20]))

    def test_no_named_product_comparisons(self):
        cfg = self.cfg["banned_copy"]
        patterns = [re.compile(p, re.I) for p in cfg.get("named_comparison_patterns", [])]
        hits = []
        for rel, text in self._copy_streams().items():
            for rx in patterns:
                for m in rx.finditer(text):
                    hits.append(f"{rel}: '{m.group(0)}'")
        self.assertEqual(hits, [], "Named product/company comparison found in video copy: " + "; ".join(hits[:20]))
