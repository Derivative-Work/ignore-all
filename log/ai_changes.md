# AI changes

Append-only. Anything the generator changed: words sung differently, sections added or dropped, structure, tempo.
Song time throughout (the take's own timeline).

## 1. 2026-12-20 — Take, length, tempo, voices, stereo

- **Length:** 333.92 s (5:33.9), with sound from 0.17 to 332.72 s. The brief aimed for roughly 4:00 including the
  spoken parts, and its shot list for about 4:15 with the opening card and the closing test footage.
- **Tempo:** about 124.5 bpm, not the brief's 112. A straight line through librosa's beats on the drums, percussion and
  bass stems reads 124.8 for 0–110 s, 124.7 for 110–220 s and 124.1 for 220–320 s.
- **No faster final chorus or outro by that measure.** The last stretch is slower, not faster: 123.4 for 290–320 s and
  118.2 for 320–334 s. The brief asks for a faster final chorus and an outro at about 132.
- **Voices:** the style prompt asked for a baritone and a female alto, the lyric tags for a female chanteuse and a male
  tenor (`log/prompts/m0_suno.md`). The lead stem's pitch (pYIN, median per 10 s) sits at 264–294 Hz from
  20 to 60 s, 188–210 Hz from 90 to 120 s and 263–349 Hz from 150 to 200 s. That would fit the lyric tags, a higher Hypnotist
  and a lower Volunteer, if verse 2 falls at about 90–120 s. Pitch alone doesn't settle it, there is no transcript yet,
  and the agent can't hear the take: the human's ear decides (`docs/plan.md`, question 2).
- **Stereo:** the style prompt asks for "warm mono tape"; the take is wide stereo. Left and right correlate at 0.82 over
  the song (0.60 at 10–18 kHz), and the strings (0.25), brass (0.43), backing vocals (0.44) and percussion (0.45) stems
  are the widest (`timing/mono_check.json`). Folded to mono for the post-filter (decisions 4).
- **Words and structure:** not yet compared; that needs the transcripts (M1).
