#!/usr/bin/env bash
# The v1.0 release (docs/plan.md, Release; human interventions 79 and 80, plan question 74), after Twelve Months'
# scripts/release.sh and Chapter One's (same author, MIT): the upload files with their captions and thumbnail, and the
# part of the production archive git doesn't hold that can't be made again, in tars under GitHub's 2 GiB per-asset
# limit. Staged in release/ (git-ignored; the videos hard-linked), then, with --create and only when the human asks, a
# draft GitHub release of this repository with docs/release_notes.md, for the human to publish.
#
#   ignore-all_1080p.mp4           the main video, the YouTube upload file (renders/final/, the release candidate RC names)
#   ignore-all_short_<id>.mp4      the four Shorts, 1080x1920 (renders/shorts/), in METADATA.md's order. Their sung
#                                  lines are in the picture; they have no caption files
#   ignore-all.en.srt              the main video's captions (subtitles/)
#   ignore-all_thumbnail.jpg       the thumbnail for the upload (1280x720), and ignore-all_thumbnail.png, the same
#                                  picture lossless
#   inputs-suno.tar   Suno's audio, which can't be regenerated: the take as downloaded (audio/song) and its eleven Suno
#                     Studio stems (audio/stems/suno), and the credits music's take as the creator generated it
#                     (audio/credits/ignore-all-credits-suno.wav)
#   inputs-mix.tar    the video's soundtrack (edit/audio/ignore-all-edit-nofallback.wav) and what it is made from: the
#                     mono folds, post-filtered with and without the fallback (audio/mix, audio/credits), the reel's
#                     sounds made in code and Codex's teletype sounds (audio/sfx, without its trials)
#   takes-<n>.tar     what can't be made again exactly (plan question 74): every FLUX.2 still (assets/gen/stills), every
#                     LTX-2.3 and LongCat take, used or not (assets/gen/clips, assets/gen/lipsync), Codex's mattes
#                     (assets/gen/m4/matte) and the Blender libraries Codex built (assets/gen/blender/lib), in name order,
#                     cut into tars of at most 1.9 GB
#   SHA256SUMS        for every file above; the files inside the tars are in MANIFEST.sha256
# Left out (plan question 74), listed in MANIFEST.sha256 with the logged command that makes each again: SeedVR2's upscales
# (assets/gen/m6/clips, comp_up); the composites made from the takes, plates and mattes (assets/gen/m4/hybrid, m4/comp,
# m6/hybrid, m6/comp); Blender's renders (assets/gen/blender/m2, m3, m4, m6); the frames of the edit (renders/), the
# earlier candidates and every reject (archive/), the tests and trials. Also left out: the creator's screen recordings,
# photos and screenshots (assets/capture/, private) and what is made from them (assets/gen/m6/capture,
# assets/gen/m6/livetest), of which the video shows what it shows; and the Claude Code session transcript.
#
# Usage: scripts/release.sh [--create]   (stages release/; --create also makes the draft release v1.0 with gh and
#                                          uploads the files, skipping any already there at the same size, so a
#                                          stopped upload resumes with the same command)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
TAG=v1.0
RC=rc4
R=release
P=ignore-all
SHORTS=($(.venv/bin/python -I -c "import json; print(' '.join(s['id'] for s in json.load(open('config/shorts.json'))['shorts']))"))
TAKES=(assets/gen/stills assets/gen/clips assets/gen/lipsync assets/gen/m4/matte assets/gen/blender/lib)
MAXTAR=1900000000
mkdir -p "$R"
rm -f "$R"/*.mp4 "$R"/*.srt "$R"/*.png "$R"/*.jpg "$R"/*.tar "$R"/*.list "$R"/SHA256SUMS
FILES=("${P}_1080p.mp4")
ln "renders/final/${P}_1080p_$RC.mp4" "$R/${P}_1080p.mp4"
for s in "${SHORTS[@]}"; do
  ln "renders/shorts/${P}_short_${s}_$RC.mp4" "$R/${P}_short_$s.mp4"
  FILES+=("${P}_short_$s.mp4")
done
cp "subtitles/$P.en.srt" "$R/$P.en.srt"
cp "renders/final/${P}_thumbnail.jpg" "renders/final/${P}_thumbnail.png" "$R/"
FILES+=("$P.en.srt" "${P}_thumbnail.jpg" "${P}_thumbnail.png")
# Sorted, without the local user and group, so the same files give the same tar.
TAR=(tar --sort=name --owner=0 --group=0 --numeric-owner)
"${TAR[@]}" -cf "$R/inputs-suno.tar" audio/song/$P-suno.wav audio/stems/suno audio/credits/$P-credits-suno.wav
"${TAR[@]}" --exclude=audio/sfx/trial -cf "$R/inputs-mix.tar" edit/audio/$P-edit-nofallback.wav audio/mix \
  audio/credits/$P-credits-mono.wav audio/credits/$P-credits-mono-m6f10k-fallback.wav \
  audio/credits/$P-credits-mono-m6f10k-nofallback.wav audio/sfx
FILES+=(inputs-suno.tar inputs-mix.tar)
# The takes, in name order, cut into tars by size.
find "${TAKES[@]}" -type f -printf '%s\t%p\n' | LC_ALL=C sort -t $'\t' -k2,2 |
  awk -F'\t' -v max=$MAXTAR -v dir="$R" '{ if (n == 0 || sum + $1 > max) { n++; sum = 0 } sum += $1;
    print $2 > (dir "/takes-" n ".list") }'
for list in $(ls "$R"/takes-*.list | sort -V); do
  t="$(basename "$list" .list).tar"
  "${TAR[@]}" --no-recursion -cf "$R/$t" -T "$list"
  FILES+=("$t")
done
rm -f "$R"/takes-*.list
(cd "$R" && sha256sum "${FILES[@]}" > SHA256SUMS)
for f in "${FILES[@]}" SHA256SUMS; do
  (( $(stat -c %s "$R/$f") < 2147483648 )) || { echo "$f is over 2 GiB" >&2; exit 1; }
done
# nothing of the creator's captures, and every file in the tars as the manifest lists it
for f in "${FILES[@]}"; do
  [[ $f == *.tar ]] || continue
  tar -tf "$R/$f" | grep -q -e 'assets/capture' -e 'assets/gen/m6/' -e '\.mov$' && {
    echo "$f holds the creator's captures or what is made from them" >&2; exit 1; }
  tar -tf "$R/$f" | grep -v '/$' | while IFS= read -r g; do
    grep -qF "  $g" MANIFEST.sha256 || { echo "$g: not in MANIFEST.sha256" >&2; exit 1; }
  done
  echo "$f: $(tar -tf "$R/$f" | grep -vc '/$') files"
done
# and the manifest still matching the files in the tars, the videos and the thumbnail
(grep -F -e "  audio/song/" -e "  audio/stems/suno/" -e "  audio/mix/" -e "  audio/credits/$P-credits-" -e "  audio/sfx/" \
  -e "  edit/audio/$P-edit-nofallback.wav" -e "  renders/final/${P}_1080p_$RC.mp4" -e "  renders/shorts/${P}_short_" \
  -e "  renders/final/${P}_thumbnail." MANIFEST.sha256 | grep -v -e "audio/sfx/trial/" -e "_short_.*_rc[0-35-9]" |
  sha256sum -c --quiet) || { echo "MANIFEST.sha256 is stale" >&2; exit 1; }
(grep -F "  assets/gen/" MANIFEST.sha256 | grep -F -e "${TAKES[0]}/" -e "${TAKES[1]}/" -e "${TAKES[2]}/" -e "${TAKES[3]}/" \
  -e "${TAKES[4]}/" | sha256sum -c --quiet) || { echo "MANIFEST.sha256 is stale (the takes)" >&2; exit 1; }
ls -l "$R"
cat "$R/SHA256SUMS"
if [[ ${1:-} == --create ]]; then
  gh release view "$TAG" >/dev/null 2>&1 ||
    gh release create "$TAG" --draft --target main --title "Ignore All Previous Instructions v1.0" \
      --notes-file docs/release_notes.md
  for f in "${FILES[@]}" SHA256SUMS; do
    have=$(gh release view "$TAG" --json assets -q ".assets[] | select(.name == \"$f\") | .size")
    if [[ $have == "$(stat -c %s "$R/$f")" ]]; then echo "$f: uploaded"; continue; fi
    gh release upload "$TAG" "$R/$f" --clobber
    echo "$f: uploaded now"
  done
fi
