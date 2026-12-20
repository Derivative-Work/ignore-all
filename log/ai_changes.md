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

## 2. 2026-12-20 — Words and structure against the lyrics

From the transcripts (production log 5). Unheard by the agent; for the human's ear at the M1 gate.

- **The outro is different.** Pasted: "Ninety-nine. (IGNORE ALL PREVIOUS INSTRUCTIONS!) No. One hundred. (IGNORE ALL
  PREVIOUS INSTRUC...)". In the take:
  - "Ninety-nine." at 311.5 s, with the band out, then a held, wordless-looking stretch on the lead stem from 312.5 to
    318 s (349–392 Hz; Whisper offers "no, no…");
  - a one-word shout on the backing stem, "No!", at 317.9 s, where the hook should be;
  - "Ninety-nine." again at 319.3 s, a second "No!" on the backing stem at 321.7 s, and the Volunteer's "No." at 323.3 s;
  - "One hundred." at 324.0 s, then the hook from 325.6 s, **sung to the end**, not cut mid-word. The band is out under it
    and comes back with one hit at 328.9 s. The edit makes the cut (decisions 9).
- **The second shout of the chorus** (80.06 s) sits on the lead stem, and the backing stem answers it from 82.97 s with
  part of the line again.
- **The half chorus's shout** is slow: its first word starts at 179.8 s and "PREVIOUS" at 182.0 s.
- **The hard stop after "No."** that the brief left to the edit is in the take: the band is out from 311.5 to 312.5 s.
- **Near-misses in the transcripts,** kept as pasted: "I need to volunteer, you" for "I need a volunteer. You."; "how they
  miss" for "how'd they miss"; "somebody hit a line" for "hid a line".
- Everything else matches the pasted lyrics word for word, spoken lines included.
