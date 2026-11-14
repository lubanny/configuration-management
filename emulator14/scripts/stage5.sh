#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
exec python3 -m src.main --vfs examples/deep.csv --script examples/stage5.txt
