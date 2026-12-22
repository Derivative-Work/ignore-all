#!/usr/bin/env bash
# GPU renders for Codex (human interventions 25; decisions 34). Codex's workspace-write sandbox has no NVIDIA devices, so
# Codex asks to run this one script outside it, and the auto-reviewer approves this script and nothing else
# (log/prompts/codex/auto_review_policy.md). The script then puts Blender back in a jail of its own (bubblewrap) that adds
# the GPU and nothing more: no network, the file system read-only except scratch/, assets/gen/blender/, review/m3/,
# review/m4/ and NVIDIA's shader caches. Codex's own Blender (scratch/tools/), as on the CPU.
# Before rendering it checks its arguments (no shell syntax can reach the command line), takes the GPU lock
# (scratch/locks/gpu.lock, which the agent's own GPU runs take too), and refuses when the machine is busy: another
# Blender or ComfyUI running, over 1.5 GB of video memory in use or a GPU process holding over 500 MiB, or under 20 GB of RAM available (CLAUDE.md, memory plan). It caps memory
# (capped.sh 18), logs power and memory (power_run.sh, log/render_logs/codex_<name>_*), stops after 4 hours, and writes
# one line per call to log/render_logs/codex_gpu.tsv.
# Usage: scripts/codex_gpu.sh probe
#        scripts/codex_gpu.sh render <name> blender/<script>.py key=value ... (out= under scratch/, assets/gen/blender/,
#        review/m3/ or review/m4/; device=gpu is added)
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
ROOT=$PWD
BLENDER=scratch/tools/blender-5.2.6-linux-x64/blender
LOCK=scratch/locks/gpu.lock
TSV=log/render_logs/codex_gpu.tsv
die() { echo "codex_gpu.sh: $1" >&2; exit "${2:-2}"; }

jail() {
  local a=(--ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --tmpfs "$HOME/.cache" --unshare-net --unshare-pid
           --die-with-parent --chdir "$ROOT")
  for d in /dev/nvidia0 /dev/nvidiactl /dev/nvidia-uvm /dev/nvidia-uvm-tools /dev/nvidia-modeset; do
    [ -e "$d" ] && a+=(--dev-bind "$d" "$d")
  done
  for d in scratch assets/gen/blender review/m3 review/m4; do a+=(--bind "$ROOT/$d" "$ROOT/$d"); done
  for d in "$HOME/.nv" "$HOME/.cache/nvidia"; do [ -d "$d" ] && a+=(--bind "$d" "$d"); done
  echo bwrap "${a[@]}"
}

busy() {
  pgrep -f "blender -b" >/dev/null && { echo "another Blender is running"; return 0; }
  pgrep -f "ComfyUI/main.py" >/dev/null && { echo "ComfyUI is running"; return 0; }
  # Video memory, not utilisation: the desktop playing a video reads as 40% busy (production log 69).
  local used big avail
  used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)
  [ "$used" -gt 1500 ] && { echo "the GPU holds ${used} MiB"; return 0; }
  big=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F', ' '$2 > 500 {print $1}' | head -1)
  [ -n "$big" ] && { echo "process $big holds over 500 MiB of video memory"; return 0; }
  avail=$(awk '/MemAvailable/ {print int($2/1048576)}' /proc/meminfo)
  [ "$avail" -lt 20 ] && { echo "only ${avail} GB of RAM available"; return 0; }
  return 1
}

mkdir -p scratch/locks review/m4 log/render_logs
case "${1:-}" in
  probe)
    $(jail) nvidia-smi -L
    if why=$(busy); then echo "busy: $why"; else echo "idle"; fi
    exit 0 ;;
  render) ;;
  *) die "usage: $0 probe | render <name> blender/<script>.py key=value ..." ;;
esac

name=${2:-}; script=${3:-}; shift 3 2>/dev/null || die "render needs a name and a script"
[[ $name =~ ^[a-z0-9_]{1,40}$ ]] || die "name: lower-case letters, digits and _ only"
[[ $script =~ ^blender/[A-Za-z0-9_]+\.py$ ]] && [ -f "$script" ] && [ ! -L "$script" ] || die "script: an existing blender/<name>.py"
args=(); out=""
for kv in "$@"; do
  [[ $kv =~ ^[a-z_]{1,20}=[A-Za-z0-9_.,:/+-]{0,200}$ ]] || die "argument '$kv': key=value, no spaces or shell syntax"
  [[ $kv == *..* ]] && die "argument '$kv': no '..'"
  case "$kv" in
    device=gpu) continue ;;
    device=*) die "device: this script renders on the GPU only" ;;
    out=*) out=${kv#out=}
           [[ $out =~ ^(scratch|assets/gen/blender|review/m3|review/m4)(/|$) ]] || die "out: under scratch/, assets/gen/blender/, review/m3/ or review/m4/" ;;
  esac
  args+=("$kv")
done
[ -n "$out" ] || die "out= is required"
args+=(device=gpu)

exec 9>"$LOCK"
flock -n 9 || die "busy: another GPU job holds $LOCK" 75
if why=$(busy); then die "busy: $why" 75; fi

start=$(date -Is)
line() { printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$start" "$1" "$2" "$name" "$script" "${args[*]}" >> "$TSV"; }
# A line when the call starts, so a call that is killed outright is still on record; another when it ends.
line - started
# Signalled (Codex stopping its own command): stop this call's Blender, whose session capped.sh detaches, and only it
# (power_run.sh's command line holds the same words, and killing it would leave its loggers running: production log 69);
# power_run.sh then closes its logs, and the call is written down as killed.
blenders() {
  local p
  for p in $(pgrep -f -- "--python $script -- ${args[*]}"); do
    [ "$(cat /proc/"$p"/comm 2>/dev/null)" = blender ] && echo "$p"
  done
}
stop() {
  trap '' TERM INT HUP
  kill -TERM $(blenders) 2>/dev/null; sleep 3; kill -KILL $(blenders) 2>/dev/null
  wait "$run"
  line "$(date -Is)" killed; exit 143
}
trap stop TERM INT HUP
scripts/power_run.sh "codex_$name" \
  "scripts/capped.sh 18 timeout 4h $(jail) $BLENDER -b --factory-startup -setaudio None --python $script -- ${args[*]}" </dev/null &
run=$!
wait "$run"
status=$?
line "$(date -Is)" "$status"
exit $status
