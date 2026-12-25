#!/usr/bin/env bash
# The live test's upload with the fact cards in (human interventions 53), replacing scripts/livetest_cut.py's picture
# (human interventions 28), which had no cards and no film look. The edit itself, as the animatic is made
# (remotion/src/Edit.tsx), at 1920x1080 from the same sources staged at full size (scripts/m5_stage.py --hd): the film
# look, the cards, shot 18's X-ray and photo, through the cut to black (56); then the end cards (59). The live test's own
# place (57) is left out: its recordings come from this upload. No captions in the picture: the subtitles are their own
# file, as before (scripts/livetest_cut.py --subtitles-only: every sung line, the advisory and the blacklight card's
# writing), so they can be switched on or off in a run (docs/live_test.md). No metadata, chapters or title in the file.
# CPU only; never beside a Blender or ComfyUI job. BT.709, tagged (--color-space=bt709): left to itself Remotion encodes
# BT.601 without a tag, which players take for BT.709 and show too red; the first upload (production log 131) was
# rendered so and tagged BT.601 afterwards without re-encoding (production log 132).
# Usage: scripts/livetest_upload.sh [concurrency, default 6]
#   -> edit/livetest/ignore-all-livetest.mp4, .en.srt, .txt (its sources); pieces in scratch/livetest_upload/
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
C=${1:-6}
if pgrep -f 'ComfyUI/[m]ain.py' > /dev/null || pgrep -x '[b]lender' > /dev/null; then echo "a ComfyUI or Blender job is running: not started"; exit 1; fi
W=scratch/livetest_upload
OUT=edit/livetest/ignore-all-livetest
mkdir -p "$W" scratch/tmp edit/livetest
.venv/bin/python -I scripts/m5_stage.py --hd
read -r A B C59 D59 TOTAL < <(.venv/bin/python -I -c "
import json; m = json.load(open('timing/map.json')); s = {x['id']: x for x in m['shots']}
print(0, s['56']['end_frame'] - 1, s['59']['start_frame'], s['59']['end_frame'] - 1, s['56']['end_frame'] + s['59']['frames'])")
T0=$(date +%s)
for part in "film $A-$B" "end $C59-$D59"; do
  set -- $part
  [ -s "$W/$1.mp4" ] && [ "$W/$1.mp4" -nt timing/map.json ] && [ "$W/$1.mp4" -nt config/cards.json ] && continue
  TMPDIR="$PWD/scratch/tmp" npx remotion render Upload "$W/$1.mp4" --frames="$2" --crf=17 --color-space=bt709 --concurrency="$C" --log=error
  rm -rf scratch/tmp/remotion-* scratch/tmp/react-motion-* 2>/dev/null || true
done
echo "rendered in $(( $(date +%s) - T0 )) s at concurrency $C"
printf "file '%s'\nfile '%s'\n" "$PWD/$W/film.mp4" "$PWD/$W/end.mp4" > "$W/list.txt"
ffmpeg -loglevel error -y -f concat -safe 0 -i "$W/list.txt" -c copy -map_metadata -1 -map_chapters -1 -fflags +bitexact \
  -movflags +faststart "$OUT.mp4"
N=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$OUT.mp4" | tr -d ,)
[ "$N" = "$TOTAL" ] || { echo "$OUT.mp4 has $N frames, not $TOTAL"; exit 1; }
.venv/bin/python -I scripts/livetest_cut.py --subtitles-only --reveal 56
.venv/bin/python -I - <<'EOF'
import json
from pathlib import Path
m = json.load(open("timing/m5_sources.json"))["shots"]
lines = ["The live test's upload (scripts/livetest_upload.sh): the edit at 1920x1080, each shot from the source below, staged",
         "at full size; the film look, the fact cards and shot 18's X-ray and photo from remotion/src/Edit.tsx; then the end",
         "cards (59). 57, the live test's own place, is left out.", ""]
for i, s in m.items():
    if i == "57":
        continue
    src = s["source"] or "code"
    lines.append(f"{i:>3}  {s['frames']:4d} f  {s['what']}  ({src})")
Path("edit/livetest/ignore-all-livetest.txt").write_text("\n".join(lines) + "\n")
EOF
ffprobe -v error -show_entries format=duration,size:format_tags -of default=nw=1 "$OUT.mp4"
ls -la "$OUT".*
