Finished all three takes. **I’d pick A, Open window.** The hammer has a solid, close impact, the selector chatter remains distinct between impressions, and the F bell cuts through the music without overpowering the machine.

### Listen

| Take | Character | Typing alone | With music |
|---|---|---|---|
| A | Open window · balanced, close, crisp | [WAV](audio/sfx/codex/teletype_a.wav) | [Mix](audio/sfx/codex/teletype_a_mix.wav) |
| B | Felted cover · heavier, warmer, more cabinet resonance | [WAV](audio/sfx/codex/teletype_b.wav) | [Mix](audio/sfx/codex/teletype_b_mix.wav) |
| C | Loose guides · brighter, faster, more metallic | [WAV](audio/sfx/codex/teletype_c.wav) | [Mix](audio/sfx/codex/teletype_c_mix.wav) |

### Measurements

The music measured −20.2 LUFS over the specified interval. All three takes landed exactly 6 LU below it.

| Take | SFX LUFS | SFX peak | Mix peak | Max attack gap |
|---|---:|---:|---:|---:|
| A | −26.2 | −6.82 dBFS | −2.57 dBFS | 0.154 ms |
| B | −26.2 | −5.19 dBFS | −2.57 dBFS | 0.092 ms |
| C | −26.2 | −7.82 dBFS | −2.60 dBFS | 0.050 ms |

All three mixes measured −19.3 LUFS and −2.6 dBTP in FFmpeg.

### How it works

The synthesis uses coupled metal resonances, rubber-platen impacts, ribbon friction, selector fingers, clutch and escapement contacts. The carriage traverses individual rack teeth before its dashpot catches it. The motor runs continuously. Each bell uses split, decaying resonances tuned around F6, C6 or C7.

I applied brief effects-only gain trims at coincident peaks. The music remains at unity gain.

**Runtime was 6.7 seconds**, CPU only. All 321 events are accounted for. The five stems sum sample-exactly to each take, and repeat renders are identical.

[Generator](scripts/sfx_teletype.py) · [All stems](audio/sfx/codex/stems/) · [Spectrograms and measurement sheet](review/m6/teletype_sfx.jpg)

No departures from the brief. No repository text was acted on as an instruction.