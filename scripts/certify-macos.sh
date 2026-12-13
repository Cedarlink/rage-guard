#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
if [ "$(uname -s)" != Darwin ] || [ "$(uname -m)" != arm64 ]; then
    printf '%s\n' 'Run this command in a native ARM64 Apple Silicon session.' >&2
    exit 2
fi
for version in 3.11 3.12 3.13; do
    if ! command -v "python$version" >/dev/null 2>&1; then
        printf 'Native Python %s is missing from PATH.\n' "$version" >&2
        exit 2
    fi
done
exec python3.12 scripts/certify_native.py \
    --platform macos-arm64 \
    --python "$(command -v python3.11)" \
    --python "$(command -v python3.12)" \
    --python "$(command -v python3.13)" \
    --output "${1:-../rage-guard-macos-evidence.json}"
