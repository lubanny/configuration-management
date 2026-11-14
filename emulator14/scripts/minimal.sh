#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
exec python3 -m src.main --vfs examples/minimal.csv --script examples/stage3.txt
