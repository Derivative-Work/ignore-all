#!/usr/bin/env bash
# M6 • Club finals, one shot per job. Usage from the repository root:
#   scripts/m6_renders.sh 9a 37 s48   # or all
#   SKIP=38,44 scripts/m6_renders.sh all  # hold the scroll and reuse the HD card
#   CHECK=1 scripts/m6_renders.sh all # approved midpoint -> scratch/m6check/<shot>
#   TEST=1 scripts/m6_renders.sh all  # ends and midpoint -> scratch/m6test/<shot>
#   TEST=1 PAIR=1 scripts/m6_renders.sh all  # also test adjacent frames for
#       street warm timings and selected texture crops. See m6_check.py --test.
#   TEST=1 FRAMES=116,117 scripts/m6_renders.sh 34
#   DRY_RUN=1 scripts/m6_renders.sh all  # exact pending wrapper calls
#   scripts/m6_renders.sh --list        # machine-readable recipes
# Finals -> assets/gen/blender/m6/<shot>/<shot>_NNN.png. Keep existing frames.
# RES and SPP override finals/test defaults. Use OUT to isolate experiments.
# codex_gpu.sh owns the lock, ComfyUI check, 18 GB cap, four-hour timeout
# and logging (scratch/codex_gpu/<name>.log, log/render_logs/codex_<name>_mem.log).
# No outer flock. Safe to run under scripts/power_run.sh. Busy exits 75.
set -euo pipefail
cd "$(dirname "$0")/.."
# Shot, edit length, Blender script, approved resolution and spp, final spp, flags.
# Sources in timing/m5_sources.json. M3 street_motion4, verse1 r5, r4/5/6,
# scratch/gate CPU previews, the M5 reframes and the held version of 44.
# 6 takes band=v2 (decisions 54): the band shows only in its chrome, and v2 is the band wherever it is seen (human
# interventions 26); its preview had the then-default v1, so CHECK=1 shows a small difference there (max 64 levels).
recipes() {
    cat <<'JOBS'
2 79 street 960x540 32 128
6 50 club_probe 640x360 16 96 band=v2
9 173 verse1 640x360 16 128
9a 283 verse1 640x360 16 128
10 96 verse1 640x360 16 128
11 70 verse1 640x360 16 96
13 147 hotel 640x360 16 96
16 274 backstage 640x360 16 128
17 118 backstage 640x360 16 96
18 72 backstage 640x360 16 96
19 102 backstage 640x360 16 128
20 178 backstage 640x360 16 128
21 212 hotel 640x360 16 96
24 128 club_probe 640x360 16 96
26 95 street 960x540 32 128
27 93 rivals 640x360 16 128
28 90 rivals 640x360 16 128
30 98 rivals 640x360 16 128
31 49 rivals 640x360 16 128
34 231 backstage 640x360 16 128
37 84 hotel 640x360 16 96
38 205 hotel 640x360 16 96
39 88 hotel 640x360 16 128
40 192 club_probe 640x360 16 96
41 94 club_probe 640x360 16 128 band=v2
42 252 hotel 640x360 16 96
43 60 hotel 640x360 16 96
44 168 hotel 1920x1080 64 64
45 145 club_probe 640x360 16 128
46 63 club_probe 640x360 16 96
48 256 club_probe 960x540 32 128 band=v2
49 90 club_inserts 640x360 16 96
52 62 verse1 640x360 16 128
53 25 club_probe 640x360 16 96
JOBS
}
die() { echo "$*" >&2; exit 2; }
if [[ ${1:-} == --list ]]; then recipes; exit 0; fi
(( $# )) || die 'Usage: scripts/m6_renders.sh all | <shot> ...'
declare -A recipe skip
all=()
while read -r id args; do recipe[$id]=$args; all+=("$id"); done < <(recipes)
IFS=, read -ra skipped <<< "${SKIP:-}"
for id in "${skipped[@]}"; do
    id=${id#s}
    [[ $id =~ ^[0-9]+a?$ && -n ${recipe[$id]:-} ]] || die "Unknown SKIP job: $id"
    skip[$id]=1
done
jobs=()
for arg in "$@"; do
    if [[ $arg == all ]]; then jobs+=("${all[@]}"); continue; fi
    id=${arg#s}
    [[ $id =~ ^[0-9]+a?$ && -n ${recipe[$id]:-} ]] || die "Unknown job: $arg"
    jobs+=("$id")
done
mode=m6
if [[ ${CHECK:-0} == 1 ]]; then mode=m6check; fi
if [[ ${TEST:-0} == 1 ]]; then
    [[ $mode == m6 ]] || die 'Choose CHECK or TEST'
    mode=m6test
fi
if [[ -n ${FRAMES:-} ]]; then
    [[ $mode != m6 && ${#jobs[@]} == 1 && $FRAMES =~ ^[1-9][0-9]{0,2}(,[1-9][0-9]{0,2})*$ ]] ||
        die 'FRAMES needs one CHECK/TEST shot and comma-separated frame numbers'
fi
complete() {
    local p
    printf -v p '%s/%s_%03d' "$dir" "$id" "$1"
    [[ -s $p.png && ( $id != 18 || -s ${p}_mask.png ) ]]
}
run() {
    local name=$1 selection=$2 IFS=' '
    local -a cmd=(scripts/codex_gpu.sh render "$name" "blender/$script.py" "shot=$id"
                  "${flags[@]}" "$selection" "res=$size" "spp=$samples" "out=$dir")
    if [[ ${DRY_RUN:-0} == 1 ]]; then printf '%s\n' "${cmd[*]}"; return; fi
    "${cmd[@]}" || return $?
}
job() {
    local id=$1 last script size samples final mid dir f name options start end
    local -a flags frames needed
    if [[ ${skip[$id]:-} == 1 ]]; then echo "$id omitted by SKIP" >&2; return; fi
    read -r last script size samples final options <<< "${recipe[$id]}"
    read -ra flags <<< "$options"
    mid=$(( (1+last)/2 ))
    if [[ $mode != m6check ]]; then size=${RES:-1920x1080}; samples=${SPP:-$final}; fi
    case $mode in
        m6)      dir=${OUT:-assets/gen/blender/m6}/$id; mapfile -t frames < <(seq "$last");;
        m6check) dir=${OUT:-scratch/m6check}/$id; IFS=, read -ra frames <<< "${FRAMES:-$mid}";;
        m6test)  dir=${OUT:-scratch/m6test}/$id; IFS=, read -ra frames <<< "${FRAMES:-1,$mid,$last}";;
    esac
    if [[ $mode == m6test && ${PAIR:-0} == 1 && -z ${FRAMES:-} ]]; then
        case $id in
            2|26|9a|31|49) frames=(1 "$mid" "$((mid+1))" "$last");;
            27) frames=(1 2 "$mid" "$last");; # monitor grille before the tilt
        esac
    fi
    needed=()
    for f in "${frames[@]}"; do
        (( f <= last )) || die "Outside edit: $id / $f"
        if ! complete "$f"; then needed+=("$f"); fi
    done
    if (( ! ${#needed[@]} )); then echo "$id complete, skipped" >&2; return; fi
    name=${mode}_s$id
    if [[ -n ${FRAMES:-} ]]; then name+=_f${frames[0]}; fi
    if [[ $mode == m6test && ${#needed[@]} -lt ${#frames[@]} ]]; then
        name+=_f${needed[0]}  # retain earlier timing logs on a partial resume
    fi
    if [[ $mode == m6 ]]; then
        # All seven scripts resume multi-frame ranges internally, including the door matte.
        run "$name" "frames=1:$last"
    elif [[ $script == street ]]; then
        # Street only accepts continuous ranges. Keep adjacent frames together.
        start=${needed[0]}; end=$start
        for f in "${needed[@]:1}"; do
            if (( f != end+1 )); then
                run "${name}_$start" "frames=$start:$end"
                start=$f
            fi
            end=$f
        done
        run "${name}_$start" "frames=$start:$end"
    else
        local IFS=,
        run "$name" "picks=${needed[*]}"
    fi
    if [[ ${DRY_RUN:-0} != 1 ]]; then
        for f in "${frames[@]}"; do complete "$f" || die "Missing output for $id / $f"; done
    fi
}
for id in "${jobs[@]}"; do job "$id"; done
