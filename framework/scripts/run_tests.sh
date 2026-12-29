#!/bin/bash
# Run the framework quality suite (default: latest dated release).
# Usage: run_tests.sh [--release PATH] [--quick] [--report PATH]
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
python "$ROOT/framework/tests/run_tests.py" "$@"
