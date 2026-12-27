#!/usr/bin/env bash
# M6 • Club finals, one shot per job. Usage from the repository root:
#   scripts/m6_renders.sh 9a 37 s48   # or all
#   SKIP=44 scripts/m6_renders.sh all    # reuse the HD card
#   CHECK=1 scripts/m6_renders.sh all # approved midpoint -> scratch/m6check/<shot>
#   TEST=1 scripts/m6_renders.sh all  # ends and midpoint -> scratch/m6test/<shot>
#   TEST=1 PAIR=1 scripts/m6_renders.sh all  # also test adjacent frames for
#       street warm timings and selected texture crops. See m6_check.py --test.
#   TEST=1 FRAMES=116,117 scripts/m6_renders.sh 34
#   DRY_RUN=1 scripts/m6_renders.sh all  # exact pending wrapper calls
#   scripts/m6_renders.sh --list        # machine-readable recipes
#   scripts/m6_renders.sh 38 plates    # scroll, then all ten moving plates
#   CHECK=1 scripts/m6_renders.sh plates  # or individual p4, p29, p29pov, ...
#   TEST=1 scripts/m6_renders.sh plates   # scratch/m6test/<job>
#   TEST=1 scripts/m6_renders.sh tvwhite  # 1,31,60,89,95 at 640x360, 16 spp
#   scripts/m6_renders.sh tv              # tvwhite tvblack tvuv in m6/20_tv
#   TEST=1 scripts/m6_renders.sh blind    # 1,12,24,28,30,32 at 640x360, 16 spp
#   scripts/m6_renders.sh blind           # 34 straight RGBA frames in m6/20_blind/rgba
#   TEST=1 scripts/m6_renders.sh tv22white  # 1,7,30,61,100 at 640x360, 16 spp
#   scripts/m6_renders.sh tv22              # tv22white tv22black tv22uv, outside all
#   .venv/bin/python -B blender/credits_printer.py   # rebuild 59 master if the page changes
#   TEST=1 scripts/m6_renders.sh 59        # seven typing proofs
#   The M6 revisions use TEST for framing, CHECK for final-size crops.
#   Keep checks for the shared deck and the two revised plates separate
#   from any legacy previews. The p12 job registers its shadow mesh
#   to the local generated matte with project Python each frame.
#   CHECK=1 scripts/m6_renders.sh 59       # final page, full size
#   CHECK=1 RES=1920x1080 SPP=128 OUT=scratch/codex/m6_07/check scripts/m6_renders.sh 48
#   scripts/m6_renders.sh 59               # credits, outside all
# The original 178-frame 20 is retained in --list for the M5 comparison.
# Its finals are read-only. The current 20 uses blind. Both blind and tv are outside all.
# "all" remains pure shots. --list-plates lists the separate plate group.
# Finals -> assets/gen/blender/m6/<shot>/<shot>_NNN.png. Keep existing frames.
# Moving plates mirror the M4 plates/<shot>/<folder> tree beneath M6.
# RES and SPP override finals/test defaults. Use OUT to isolate experiments.
# codex_gpu.sh owns the lock, ComfyUI check, 18 GB cap, four-hour timeout
# and logging (scratch/codex_gpu/<name>.log, log/render_logs/codex_<name>_mem.log).
# No outer flock. Safe to run under scripts/power_run.sh. Busy exits 75.
set -euo pipefail
cd "$(dirname "$0")/.."
# Shot, edit length, Blender script, approved resolution and spp, final spp, flags.
# Sources in timing/m5_animatic_sources.json (the M5 previews). M3 street_motion4, verse1 r5, r4/5/6,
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
# Job, shot, relative folder, local ranges in the cut, script, final spp, flags.
# Both 29 cameras keep the original 29_NNN.png names. No unused guide frames.
plate_recipes() {
    cat <<'PLATES'
p4 4 motion 1:81 club_plates 128 band=v2
p8 8 motion_r2 1:177 verse1_plates 128
p12 12 motion_r3 1:115 verse1_plates 128 shadow=take
p15 15 motion 1:88 club_plates 128 band=v2
p23 23 motion 1:47 club_plates 128 band=v2
p29 29 motion 1:19,46:101 street_plates 128
p29pov 29 pov/motion 20:45 street_plates 128 pov=1
p36 36 motion 1:87 club_plates 128 band=v2
p47 47 motion 1:130 club_plates 128 band=v2
p50 50 motion_r2 1:106 poster_clean 128
PLATES
}
die() { echo "$*" >&2; exit 2; }
if [[ ${1:-} == --list ]]; then recipes; exit 0; fi
if [[ ${1:-} == --list-plates ]]; then plate_recipes; exit 0; fi
(( $# )) || die 'Usage: scripts/m6_renders.sh all | plates | <job> ...'
declare -A recipe skip
all=()
plates=()
while read -r id args; do recipe[$id]=$args; all+=("$id"); done < <(recipes)
while read -r id args; do recipe[$id]=$args; plates+=("$id"); done < <(plate_recipes)
recipe[59]="1200 club_probe 1920x1080 128 128"
tv=(tvwhite tvblack tvuv)
recipe[tvwhite]="95 backstage 640x360 16 128 screen=white"
recipe[tvblack]="95 backstage 640x360 16 128 screen=black"
recipe[tvuv]="95 backstage 640x360 1 1 screen=uv"
recipe[blind]="34 backstage 640x360 16 128 reveal=alpha"
tv22=(tv22white tv22black tv22uv)
recipe[tv22white]="160 club_tv_open 640x360 16 128 camera=open screen=white"
recipe[tv22black]="160 club_tv_open 640x360 16 128 camera=open screen=black"
recipe[tv22uv]="160 club_tv_open 640x360 1 1 camera=open screen=uv"
known() { [[ $1 =~ ^[a-z0-9]+$ && -n ${recipe[$1]:-} ]]; }
IFS=, read -ra skipped <<< "${SKIP:-}"
for id in "${skipped[@]}"; do
    id=${id#s}
    known "$id" || die "Unknown SKIP job: $id"
    skip[$id]=1
done
jobs=()
for arg in "$@"; do
    if [[ $arg == all ]]; then jobs+=("${all[@]}"); continue; fi
    if [[ $arg == tv ]]; then jobs+=("${tv[@]}"); continue; fi
    if [[ $arg == tv22 ]]; then jobs+=("${tv22[@]}"); continue; fi
    if [[ $arg == plates ]]; then jobs+=("${plates[@]}"); continue; fi
    id=${arg#s}
    known "$id" || die "Unknown job: $arg"
    jobs+=("$id")
done
mode=m6
if [[ ${CHECK:-0} == 1 ]]; then mode=m6check; fi
if [[ ${TEST:-0} == 1 ]]; then
    [[ $mode == m6 ]] || die 'Choose CHECK or TEST'
    mode=m6test
fi
if [[ -n ${FRAMES:-} ]]; then
    [[ $mode != m6 && ${#jobs[@]} == 1 && $FRAMES =~ ^[1-9][0-9]{0,3}(,[1-9][0-9]{0,3})*$ ]] ||
        die 'FRAMES needs one CHECK/TEST shot and comma-separated frame numbers'
fi
in_edit() {
    local span
    for span in "${spans[@]}"; do
        if (( $1 >= ${span%:*} && $1 <= ${span#*:} )); then return 0; fi
    done
    return 1
}
complete() {
    local p
    printf -v p '%s/%s_%03d' "$dir" "$shot" "$1"
    [[ -s $p.png && ( $id != 18 || -s ${p}_mask.png ) ]]
}
run() {
    local name=$1 selection=$2 IFS=' '
    local -a cmd=(scripts/codex_gpu.sh render "$name" "blender/$script.py" "shot=$shot"
                  "${flags[@]}" "$selection" "res=$size" "spp=$samples" "out=$dir")
    if [[ ${DRY_RUN:-0} == 1 ]]; then printf '%s\n' "${cmd[*]}"; return; fi
    "${cmd[@]}" || return $?
}
job() {
    local id=$1 last script size samples final mid dir f name options start end
    local shot=$1 dest=$1 folder ranges span first
    local -a flags frames needed spans
    if [[ ${skip[$id]:-} == 1 ]]; then echo "$id omitted by SKIP" >&2; return; fi
    if [[ $id == p* ]]; then
        read -r shot folder ranges script final options <<< "${recipe[$id]}"
        size=960x540 samples=32 dest=plates/$shot/$folder
        options="mode=m6 $options"
        # The M4 club and street jobs started with full-quality keys. The
        # motion_r2 replacements for 8, 12 and 50 ran as motion only.
        if [[ $mode == m6check && $folder != motion_r2 ]]; then
            options+=" warmup=128"
        fi
    else
        read -r last script size samples final options <<< "${recipe[$id]}"
        ranges=1:$last
        if [[ $id == tv22* ]]; then
            shot=22 dest=22_tv/${id#tv22}
        elif [[ $id == tv* ]]; then
            shot=20 dest=20_tv/${id#tv}
        elif [[ $id == blind ]]; then
            shot=20 dest=20_blind/rgba
        fi
    fi
    read -ra flags <<< "$options"
    IFS=, read -ra spans <<< "$ranges"
    first=${ranges%%:*} last=${ranges##*:}
    mid=$(( (first+last)/2 ))
    if [[ $mode != m6check ]]; then size=${RES:-1920x1080}; samples=${SPP:-$final}; fi
    if [[ $mode == m6check && $id == 48 ]]; then
        size=${RES:-$size} samples=${SPP:-$samples}
    fi
    if [[ $mode == m6test && ( $id == tv* || $id == blind || $id == 59 ) ]]; then
        size=640x360 samples=16
        if [[ $id == tvuv || $id == tv22uv ]]; then samples=1; fi
    fi
    case $id in
        9a|10|11|16|34|p12|p29pov)
            if [[ $mode == m6test && $id != 9a && $id != 11 ]]; then size=640x360 samples=16; fi
            if [[ $mode == m6check ]]; then
                size=1920x1080 samples=$final
                options=${options% warmup=128}
                read -ra flags <<< "$options"
            fi;;
    esac
    case $mode in
        m6)      dir=${OUT:-assets/gen/blender/m6}/$dest
                 for span in "${spans[@]}"; do
                     for ((f=${span%:*}; f<=${span#*:}; f++)); do frames+=("$f"); done
                 done;;
        m6check) dir=${OUT:-scratch/m6check}/$id; IFS=, read -ra frames <<< "${FRAMES:-$mid}";;
        m6test)  dir=${OUT:-scratch/m6test}/$id; IFS=, read -ra frames <<< "${FRAMES:-$first,$mid,$last}";;
    esac
    if [[ -z ${OUT:-} && $mode != m6 ]]; then
        case $mode:$id in
            m6check:9a|m6check:11|*:p12) dir=scratch/$mode/m6_08/$id;;
            *:p29pov) dir=scratch/$mode/m6_09/$id;;
        esac
    fi
    if [[ $id == 59 && $mode != m6 ]]; then
        dir=${OUT:-scratch/codex/m6_07/$mode}/59
        if [[ -z ${FRAMES:-} ]]; then
            if [[ $mode == m6test ]]; then frames=(1 2 30 98 600 1151 1200)
            else frames=(1200); fi
        fi
    fi
    if [[ $mode == m6test && $id == tv* && -z ${FRAMES:-} ]]; then
        if [[ $id == tv22* ]]; then frames=(1 7 30 61 100)
        else frames=(1 31 60 89 95); fi
    fi
    if [[ $mode == m6test && $id == blind && -z ${FRAMES:-} ]]; then
        frames=(1 12 24 28 30 32)
    fi
    if [[ $mode == m6test && ${PAIR:-0} == 1 && -z ${FRAMES:-} ]]; then
        case $id in
            2|26|9a|31|49) frames=(1 "$mid" "$((mid+1))" "$last");;
            27) frames=(1 2 "$mid" "$last");; # monitor grille before the tilt
        esac
    fi
    needed=()
    for f in "${frames[@]}"; do
        in_edit "$f" || die "Outside edit: $id / $f"
        if ! complete "$f"; then needed+=("$f"); fi
    done
    if (( ! ${#needed[@]} )); then echo "$id complete, skipped" >&2; return; fi
    if [[ $id == 20 && $mode == m6 && $dir == assets/gen/blender/m6/20 ]]; then
        die "The old 20 is incomplete. Use blind for the retimed shot, leaving the old finals untouched."
    fi
    name=${mode}_s$id
    if [[ $id == p* || $id == tv* || $id == blind ]]; then name=${mode}_$id; fi
    if [[ $mode == m6check && $options == *warmup=* ]]; then name+=_warm; fi
    if [[ -n ${FRAMES:-} ]]; then name+=_f${frames[0]}; fi
    if [[ $mode == m6test && ${#needed[@]} -lt ${#frames[@]} ]]; then
        name+=_f${needed[0]}  # retain earlier timing logs on a partial resume
    fi
    if [[ $mode == m6 ]]; then
        run "$name" "frames=$ranges"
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
