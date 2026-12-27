#!/usr/bin/env bash
# M6: the edit at full size. After Chapter One's scripts/m6_final.sh (same author, MIT; via
# ~/Projects/meta/template/scripts-adapt/). Stages every shot from its best source at 1920x1080
# (scripts/m5_stage.py --hd: the Blender finals in assets/gen/blender/m6/ come first once scripts/m3_cut.py lists them),
# renders remotion/src/Edit.tsx's Final composition (the look, the fact cards, the sung line burned in, 57 and the end
# cards) with the edit's sound: CRF 16, AAC 320 kbit/s, BT.709 and tagged (left to itself Remotion encodes BT.601
# without a tag, which a player takes for BT.709 and shows too red; production log 132). Then the same edit at half size
# with each shot named under the picture (EditIds, from the half-size staging; for notes), a 1280x800 copy of that small
# enough to send, and a sheet of frames. CPU only; never beside a Blender or ComfyUI job. An output that is there is kept, so a
# stopped run restarts with the same command.
# Usage: scripts/m6_final.sh [tag, default rc1] [concurrency, default 6]
#   -> renders/final/ignore-all_1080p_<tag>.mp4, review/m6/final_<tag>_ids.mp4, final_<tag>_ids_small.mp4,
#      final_<tag>.jpg; log/render_logs/m6_final_<tag>.out, m6_final_<tag>_mem.log (RAM, swap, load every 2 s)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
TAG=${1:-rc1}; C=${2:-6}
if pgrep -f 'ComfyUI/[m]ain.py' > /dev/null || pgrep -x '[b]lender' > /dev/null; then echo "a ComfyUI or Blender job is running: not started"; exit 1; fi
OUT=renders/final; L=log/render_logs; mkdir -p $OUT review/m6 scratch/tmp $L
LOG=$L/m6_final_$TAG.out
{ echo "== $(date -Is) start ($TAG)"; free -h | sed -n 2p; df -h ~ | tail -1; uptime; } >> $LOG
( while true; do echo "$(date +%T) $(free -m | awk 'NR==2{print "avail",$7} NR==3{print "swap",$3}' | tr '\n' ' ') load $(cut -d' ' -f1 /proc/loadavg)"; sleep 2; done ) >> $L/m6_final_${TAG}_mem.log 2>&1 &
SP=$!; trap 'kill $SP 2>/dev/null || true; rm -rf scratch/tmp/remotion-* scratch/tmp/react-motion-* 2>/dev/null || true' EXIT
.venv/bin/python -I scripts/m5_stage.py --hd >> $LOG
.venv/bin/python -I scripts/m5_stage.py >> $LOG
WANT=$(.venv/bin/python -I -c "import json; print(json.load(open('timing/map.json'))['frames'])")
count() { ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$1" | tr -d ,; }
MAIN=$OUT/ignore-all_1080p_$TAG.mp4
if [ ! -f $MAIN ]; then
  T0=$(date +%s)
  TMPDIR="$PWD/scratch/tmp" npx remotion render Final $OUT/part_$TAG.mp4 --crf=16 --color-space=bt709 --audio-bitrate=320k --concurrency="$C" --log=error >> $LOG 2>&1
  N=$(count $OUT/part_$TAG.mp4); [ "$N" = "$WANT" ] || { echo "the render has $N frames, the edit has $WANT" | tee -a $LOG; exit 1; }
  ffmpeg -loglevel error -y -i $OUT/part_$TAG.mp4 -map 0 -c copy -map_metadata -1 -map_chapters -1 -fflags +bitexact -movflags +faststart $MAIN && rm $OUT/part_$TAG.mp4
  echo "== $(date -Is) $MAIN rendered in $(( $(date +%s) - T0 )) s at concurrency $C" | tee -a $LOG
  rm -rf scratch/tmp/remotion-* scratch/tmp/react-motion-* 2>/dev/null || true
fi
IDS=review/m6/final_${TAG}_ids.mp4
if [ ! -f $IDS ]; then
  T0=$(date +%s)
  TMPDIR="$PWD/scratch/tmp" npx remotion render EditIds review/m6/part_$TAG.mp4 --crf=17 --color-space=bt709 --concurrency="$C" --log=error >> $LOG 2>&1
  N=$(count review/m6/part_$TAG.mp4); [ "$N" = "$WANT" ] || { echo "the labelled render has $N frames, the edit has $WANT" | tee -a $LOG; exit 1; }
  mv review/m6/part_$TAG.mp4 $IDS
  echo "== $(date -Is) $IDS rendered in $(( $(date +%s) - T0 )) s" | tee -a $LOG
fi
# The copy to send: 1280x800, two passes at 470 kbit/s with AAC 96 kbit/s, about 28 MiB for the 6:54 edit, under the
# 30 MiB a file can be sent. CRF 31 at full size made 41 MB, and at 500 kbit/s 1920 wide lost the cards' fade-ins to
# blocks (production log 140). 520 kbit/s made 30.5 MiB once the edit ran 6:54 (rc3; production log 163).
SMALL=review/m6/final_${TAG}_ids_small.mp4
if [ ! -f $SMALL ]; then
  PL=scratch/send_$TAG; mkdir -p $PL
  X="-vf scale=1280:800:flags=lanczos -c:v libx264 -preset slow -b:v 470k -passlogfile $PL/x"
  nice ffmpeg -loglevel error -y -i $IDS $X -pass 1 -an -f null /dev/null
  nice ffmpeg -loglevel error -y -i $IDS $X -pass 2 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $SMALL
fi
ffmpeg -loglevel error -y -i $MAIN -vf "select='not(mod(n,$(( WANT / 48 + 1 ))))',scale=480:-1,tile=8x6" -frames:v 1 -q:v 3 review/m6/final_$TAG.jpg
ls -la $MAIN review/m6/final_${TAG}*.mp4 review/m6/final_$TAG.jpg | tee -a $LOG
ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,color_space,color_primaries,r_frame_rate,sample_rate,bit_rate:format=duration -of default=nw=1 $MAIN | tr '\n' ' ' | tee -a $LOG; echo
ffmpeg -nostats -i $MAIN -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -A12 "Summary:" | grep -E "I:|LRA:|Peak:" | tr '\n' ' ' | tee -a $LOG; echo
