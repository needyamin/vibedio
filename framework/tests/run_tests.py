#!/usr/bin/env python3
"""Quality test suite runner for the VIDEO production framework (stdlib only).

Usage:
  python framework/tests/run_tests.py [--release PATH] [--quick] [--report PATH]
"""
import argparse
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))

from checks import common  # noqa: E402
from checks import (  # noqa: E402
    test_copy_policy,
    test_media_spec,
    test_no_footer,
    test_structure,
    test_timings,
)

MODULES = [test_structure, test_no_footer, test_copy_policy, test_timings, test_media_spec]


def latest_release(videos_root):
    candidates = sorted(
        (p for p in videos_root.glob("*/*") if p.is_dir() and (p / "manifest.json").exists()),
        key=lambda p: (p.parent.name, p.name),
    )
    if not candidates:
        raise SystemExit(f"No dated releases with manifest.json found under {videos_root}")
    return candidates[-1]


def iter_tests(suite):
    for item in suite:
        if item is None:
            continue
        if isinstance(item, unittest.TestSuite):
            yield from iter_tests(item)
        else:
            yield item


def main():
    parser = argparse.ArgumentParser(description="Run VIDEO framework quality tests")
    parser.add_argument("--release", type=Path, help="Release folder (default: latest dated release)")
    parser.add_argument("--profile", help="Profile key in video_spec.json (default: from manifest or spec default)")
    parser.add_argument("--quick", action="store_true", help="Skip slow full-media checks (frame count, audio levels, MP4 frame sampling)")
    parser.add_argument("--report", type=Path, help="Explicit path for JSON report")
    parser.add_argument("--quiet", action="store_true", help="Minimal console output")
    args = parser.parse_args()

    release = (args.release or latest_release(common.WORKSPACE_ROOT / "videos")).resolve()
    if not release.exists():
        raise SystemExit(f"Release folder not found: {release}")
    manifest_path = release / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    slug = manifest.get("slug") or release.name.split("_", 1)[1] if "_" in release.name else release.name
    profile = args.profile or manifest.get("profile") or common.spec()["default_profile"]

    common.CTX = {
        "release": release,
        "slug": slug,
        "profile": profile,
        "quick": args.quick,
    }

    loader = unittest.TestLoader()
    suite = unittest.TestSuite(loader.loadTestsFromModule(m) for m in MODULES)
    all_tests = list(iter_tests(suite))  # collect before run: unittest clears indices after class teardown
    result = unittest.TextTestRunner(verbosity=1 if args.quiet else 2, stream=sys.stdout).run(suite)

    failed = {t.id(): msg for t, msg in result.failures + result.errors}
    skipped = {t.id(): msg for t, msg in result.skipped}
    details = []
    for test in all_tests:
        tid = test.id()
        if tid in failed:
            status, message = "FAIL", failed[tid].strip().splitlines()[-1]
        elif tid in skipped:
            status, message = "SKIP", skipped[tid]
        else:
            status, message = "PASS", ""
        details.append({"test": tid, "status": status, "message": message})

    now = datetime.now()
    report = {
        "generated_at": now.isoformat(timespec="seconds"),
        "release": str(release.relative_to(common.WORKSPACE_ROOT)).replace("\\", "/"),
        "release_id": manifest.get("release_id", release.name),
        "slug": slug,
        "profile": profile,
        "quick": args.quick,
        "summary": {
            "total": result.testsRun,
            "passed": sum(1 for d in details if d["status"] == "PASS"),
            "failed": sum(1 for d in details if d["status"] == "FAIL"),
            "skipped": sum(1 for d in details if d["status"] == "SKIP"),
            "ok": result.wasSuccessful(),
        },
        "results": details,
    }

    report_path = args.report or (release / "reports" / f"qc_{now.strftime('%Y%m%d_%H%M%S')}.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (release / "qc_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"QC REPORT: {report_path}")
    print(f"QC SUMMARY: {report['summary']['passed']} passed, {report['summary']['failed']} failed, "
          f"{report['summary']['skipped']} skipped (total {report['summary']['total']})")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
