# M6: the credits music, a Suno take (run by the human)

Clip `ee06e69b-0201-4b80-bf06-9e3c3654d30f` ("Ignore All Previous Instructions" on Suno),
https://suno.com/song/ee06e69b-0201-4b80-bf06-9e3c3654d30f, created 2026-12-27T03:56:02.859Z (Dec 26, 22:56 at the
creator's), updated 03:56:16.081Z, `batch_index` 1. Record: `docs/suno/credits/clip.json` (`scripts/suno_clip.py`); the
page's text `docs/suno/credits/page.txt`. The download: `audio/credits/ignore-all-credits-suno.wav` (production log 150).

## Where the prompt comes from

The planning chat's message 30 (`docs/planning_chat/2026-12-26/planning_chat.md`, section 30; Claude's answer to "hm try
the teletype"): the style prompt, the exclude list and the structure tags below are that message's, word for word. The
same message proposes the typing in code from the credit text (a strike per character, a return at each line's end, one
bell on the last character only), and says why "typewriter" and "bell" are excluded: to stay clear of a 1950 typewriter
novelty piece still in copyright, whose bell rings at every line. No artist or song name is in the prompt.

## Settings

Model v6.1 (`chirp-junco`), max mode, sliders `style_weight` 0.8, `weirdness_constraint` 0.25, `aug_creativity` 0. No
seed is exposed. 77.12 s; no vocals in the record (`has_vocal` false); not instrumental by the switch (the style prompt
asks for it); no stems. Not public. **The record marks it a cover** (`task` "cover", badge "COVER", `is_remix` true,
attribution "remix") **of a private clip of the same account, without naming it** (`cover_clip_id` all zeros). Which clip
it covers is a question for the human (plan, open questions).

## Style prompt as the record has it (verbatim, `metadata.tags`)

```
1950s light orchestral novelty piece, instrumental, brisk 2/4 at about 132 bpm, bright major key, crisp staccato strings, pizzicato, chattering woodwinds, xylophone and woodblock figures, brushed snare, playful muted trumpet, tidy phrases with short rests between them, warm mono radio-orchestra recording, short and neat, ends on a single button chord
```

## Exclude styles as the record has them (verbatim, `metadata.negative_tags`)

```
vocals, choir, typewriter, bell, Morse code, beeps, synth, drum kit, big band, swing, exotica, cinematic, epic, lo-fi, slow, sad, fade out
```

## Lyrics field (verbatim, `metadata.prompt`)

```
[Intro]
[Theme A]
[Theme B]
[Theme A]
[Button Ending]
[End]
```
