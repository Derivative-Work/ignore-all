#!/usr/bin/env bash
# M2's look test: the opening as edited (shots 1 to 4, 14.54 s), in 16:9 and with scope bars -> review/m2/looktest_*.mp4.
# Stage it first: scripts/m2_stage.py. CPU. Usage: scripts/m2_looktest.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
export TMPDIR=$PWD/scratch/tmp; mkdir -p "$TMPDIR"
for v in 16x9:false scope:true; do
  nice npx remotion render LookTest "review/m2/looktest_${v%%:*}.mp4" --props="{\"scope\":${v##*:},\"film\":1}" \
    --concurrency=6 --codec=h264 --crf=16 --color-space=bt709 --audio-codec=aac --audio-bitrate=320k --log=error
done
rm -rf "$TMPDIR"/remotion-*
