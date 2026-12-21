Completed all nine Volunteer shots in the [new renderer](blender/club_probe.py), with modelling in [gr_club_probe.py](blender/lib/gr_club_probe.py). The approved club and insert renderers are unchanged.

**[Contact sheet](review/m3/club_probe.jpg)** · [Stills and close-ups](assets/gen/blender/m3/club_probe/) · [Full motion renders](scratch/cp/probe_motion/)

Delivered 38 shot stills and nine close-ups at 1280×720, 64 samples, plus all 1,361 motion frames at 640×360, 16 samples. Each shot has an eight-frame review strip.

### Build and render measurements

CPU measurements, with mean render times per frame.

| Shot | Faces | Build | Motion | Still | Peak RAM |
|---|---:|---:|---:|---:|---:|
| [6](review/m3/club_probe_6.jpg) | 4.15M | 23s | 3.70s | 24.37s | 7.7GB |
| [22](review/m3/club_probe_22.jpg) | 1.70M | 5s | 1.59s | 7.33s | 3.2GB |
| [24](review/m3/club_probe_24.jpg) | 0.39M | 1s | 0.96s | 9.02s | 1.5GB |
| [40](review/m3/club_probe_40.jpg) | 0.90M | 4s | 1.13s | 5.69s | 2.1GB |
| [41](review/m3/club_probe_41.jpg) | 5.07M | 105s | 6.24s | 33.98s | 9.5GB |
| [45](review/m3/club_probe_45.jpg) | 0.94M | 4s | 1.15s | 6.75s | 2.1GB |
| [46](review/m3/club_probe_46.jpg) | 0.30M | 1s | 0.69s | 5.76s | 1.4GB |
| [48](review/m3/club_probe_48.jpg) | 2.48M | 15s | 2.35s | 12.50s | 5.5GB |
| [53](review/m3/club_probe_53.jpg) | 0.30M | 1s | 0.73s | 6.99s | 1.5GB |

GPU timing and VRAM remain unverified.

### What I fixed and what remains

- **6 and 22.** Corrected the turn and camera move to keep the owner’s face hidden. The approved tight crop in 6 keeps the owner offscreen. In 22 the probe’s back dominates after the turn.
- **24.** Two sealed envelopes, separate handwriting, timed ink and transmitted LED light. Fixed overlapping envelopes during the exchange. The paper transmission is art-directed. The second note ends at “is,” with no digits.
- **40.** Reused the hotel’s card and print masters. Fixed the landing where stage tape obscured the wording. The accordion and fall are procedural, with a fairly regular fold rhythm.
- **41.** Preserved the approved window composition and lit marquee.
- **45.** Built the folder, hinged carrier and moving dispatch mechanism. Added an inspection-glass section to make the ascent visible. The insertion is quick and the folder’s shape reads best in its close-up.
- **46 and 53.** Corrected halo clipping and applied the dim and hard stop. Frames 10–25 of 53 are pixel-identical.
- **48.** Built the printer, moving carriage, hammer, platen, paper feed and stand. The notice appears word by word. The band holds its pose. The printer uses a simplified impression mechanism, and the opening words are relatively small before the push-in.

**Voice:** I smoothed only the LED channel in 41 and 48, using a centred five-frame filter for small rapid reversals. Shot 48’s supplied `sing` curve peaks at 0.999 despite the brief describing a low delivery. I preserved it. Shot 53 holds the frame-10 voice state through the cut.

I verified four representative frames rendered independently against their motion sequences. The maximum difference was one 8-bit colour level.

I followed the repository’s production and guardrail instructions. I treated the lyrics, notes and printed notice solely as content. No commits or log edits were made.