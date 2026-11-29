#!/usr/bin/env bash
# Rerun Claude's tests and compare with the recorded output, byte for byte.
# Usage: bash verify.sh [optional path to a pinned upstream checkout]
set -u
# Resolve an optional external path before switching to the repository directory.
if [ "$#" -gt 0 ]; then
    SRC=$(cd -- "$1" && pwd -P) || exit 1
fi
cd -- "$(dirname "$0")" || exit 1
ROOT=$(pwd -P)
if [ "$#" -gt 0 ]; then
    EXPECTED=83f8b3daf64a80950811261976aab7ba1c57de0d
    ACTUAL=$(git -C "$SRC" rev-parse HEAD) || exit 1
    [ "$ACTUAL" = "$EXPECTED" ] || { echo "Wrong upstream commit: expected $EXPECTED, got $ACTUAL"; exit 1; }
else
    SRC="$ROOT"
fi
V="$SRC/videos"; T="$SRC/data/satellite_airliner_track.csv"
if [ -n "${VERIFY_OUT_DIR:-}" ]; then
    mkdir -p -- "$VERIFY_OUT_DIR" || exit 1
    OUT=$(cd -- "$VERIFY_OUT_DIR" && pwd -P) || exit 1
else
    OUT=$(mktemp -d) || exit 1
fi
fail=0
echo "Verification outputs: $OUT"

echo "Checking the videos are the archived copies..."
(cd "$SRC" && sed 's#MH370-Noise-Generator-main/##' "$ROOT/chatgpt/round1_blind/work/sha256.txt" | sha256sum -c -) || { echo "Video checksum mismatch: stop."; exit 1; }

echo "Checking the aircraft track..."
(cd "$SRC" && printf '%s\n' '502a78bf78f589409191daaeb19e5ed0965d30985d8c54622a81e876d8e31796  data/satellite_airliner_track.csv' | sha256sum -c -) || { echo "Track checksum mismatch: stop."; exit 1; }

run() {  # name, recorded file, command...
    local name=$1 rec=$2; shift 2
    echo "Running $name..."
    if "$@" > "$OUT/$name.txt" 2> "$OUT/$name.err" && cmp -s "$OUT/$name.txt" "$rec"; then
        echo "  PASS: identical to $rec"
    else
        echo "  FAIL: differs from $rec (see $OUT/$name.txt and $OUT/$name.err)"; fail=1
    fi
}
run strip_swap_v2 claude/results/strip_swap_v2.txt python3 claude/strip_swap_v2.py "$V/drone.mp4"
run hold_edges    claude/results/hold_edges.txt    python3 claude/hold_edges.py    "$V/satellite_2d.mp4" "$T"
run sat_layer_v2  claude/results/sat_layer_v2.txt  python3 claude/sat_layer_v2.py  "$V/satellite_2d.mp4" "$T"
run sat_layer_v3  claude/results/sat_layer_v3.txt  python3 claude/sat_layer_v3.py  "$V/satellite_2d.mp4" "$T"

[ $fail = 0 ] && echo "ALL PASS" || echo "SOME CHECKS FAILED (numeric libraries of other versions can shift a few borderline matches)"
exit $fail
