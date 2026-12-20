#!/usr/bin/env bash
# M0: post-filter the mono fold of the take (scripts/mono_mix.py) with music-deslop M6f 10k, the release chain the
# human uses on every song (--source suno), twice: without the fallback (the model's change everywhere: the master, as
# in the series) and with it (where the model's output turns noisy, the input passes through), so the two can be
# compared. The input is mono because the take's stereo is too wide for the model (human interventions 4); music-deslop
# reads it as dual mono and writes two channels. music-deslop is run in place and not modified; its commit and the
# weights' sha256 are logged. From Chapter One's (same author, MIT). GPU.
# Usage: scripts/power_run.sh m0_postfilter scripts/postfilter.sh
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
MD=~/Code/music-deslop
CK=$MD/../music-deslop-data/release/m6f_10k.safetensors
IN=$ROOT/audio/mix/ignore-all-mono.wav
LOG=$ROOT/log/render_logs/m0_postfilter.log
export GIT_OPTIONAL_LOCKS=0
{
  echo "music-deslop $(git -C $MD rev-parse --short HEAD) ($(git -C $MD status --short | wc -l) uncommitted files); weights sha256 $(sha256sum $CK | cut -c1-16)…; $(date -Is)"
  echo "input $(basename "$IN") sha256 $(sha256sum "$IN" | cut -c1-16)…"
  for mode in nofallback fallback; do
    flag=""; [ $mode = nofallback ] && flag="--no-fallback"
    echo "== $mode"
    (cd $MD && /usr/bin/time -f "elapsed %e s, peak RSS %M kB" uv run --frozen python -m postfilter.infer \
      --in "$IN" --out "$ROOT/audio/mix/ignore-all-mono-m6f10k-$mode.wav" \
      --ckpt "$CK" --source suno $flag 2>&1 | grep -v -i "warn" )
  done
} | tee "$LOG"
