# M0: Suno take (run by the human)

Clip `08ceebda-4a02-43b2-a826-cefb3f1e78c4` ("Ignore All Previous Instructions" on Suno),
https://suno.com/s/TBbDyaP1anMsJydX, created 2026-12-16T05:21:54.901Z, updated 05:27:01.457Z, `batch_index` 1.
Record: `docs/suno/clip.json`. Lyrics as pasted: `lyrics/as_pasted.txt`.

## Settings

Model v6.1 (`chirp-junco`), type `gen` (not a remix or cover), not instrumental, 333.92 s. Slider `aug_creativity` 0;
`is_max_mode` true; no `style_weight` or `weirdness` in the record. No seed is exposed. Stems available (`has_stem`).
Suno's display tags: "lounge, exotica". Not public. Ownership reason: "subscribed".

## Style prompt as the record has it (verbatim, `metadata.tags`)

```
late 1950s lounge exotica, supper club, swinging mid-tempo, vibraphone lead, bongos and congas, upright bass, brushed drums, muted trumpet, flute flourishes, soft string pad, smoky baritone crooner, theatrical spoken patter, cool clear female alto, nightclub crowd shouts, call and response, live room ambience, warm mono tape
```

## Exclude styles as the record has them (verbatim, `metadata.negative_tags`)

```
bird calls, jungle sounds, theremin, surf guitar, bossa nova, big band brass, choir, operatic, disco, EDM, modern pop production
```

## The brief's style prompt (rev 28), for comparison

```
late 1950s lounge exotica, supper club, swinging mid-tempo, vibraphone lead, bongos and congas, upright bass, brushed drums, muted trumpet, flute flourishes, soft string pad, smoky female contralto chanteuse, theatrical spoken patter, cool clear male tenor, nightclub crowd shouts, call and response, live room ambience, warm mono tape
```

## Against the brief and the planning chat

- **The two voices are the other way round in the style prompt.** The record has "smoky baritone crooner" and "cool
  clear female alto" where the brief has "smoky female contralto chanteuse" and "cool clear male tenor"; the rest is the
  same, word for word. The brief's voices were swapped in planning chat 13 and 14 (2026-12-16T02:45Z), before this take
  (05:21Z), so this looks like the style prompt from before the swap, used with the lyrics from after it. The record
  doesn't say. Which voice the take gives each part: `log/ai_changes.md` 1.
- The exclude list is the brief's, word for word. No artist or song name appears in the prompt or the lyrics.
- One take with both voices, the crowd and the spoken lines. The brief planned separate takes for the Volunteer's verses,
  the crowd and the spoken lines.

## Lyrics as pasted

The brief's Suno paste block (v0.2) with one change: "[Final Chorus, faster]" is "[Final Chorus, faster, female
chanteuse]" (and one trailing space after "weren't mine."). Compared line by line with `difflib`, 87 lines each. What the
take sings of them waits for the transcripts (M1).
