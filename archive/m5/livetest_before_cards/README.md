# The live test's upload before the fact cards (production log 77 and after)

- `ignore-all-livetest.mp4`, `.en.srt`, `.txt`: `scripts/livetest_cut.py --reveal 56`, as last made (production log 77, with 44's
  level hold made later): shots 1 to 56 full frame without the film look or the cards, 18 holding its door, ending at 56.
- Replaced at human interventions 53 ("Put the fact cards in the live-test") by `scripts/livetest_upload.sh`: the edit itself at
  1920x1080, with the look, the cards, 18's X-ray and photo, and the end cards.
- The video is git-ignored and listed in `MANIFEST.sha256`.
