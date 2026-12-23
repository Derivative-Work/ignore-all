# The Glass Room • M4 plates

[Contact sheet](plates_club.jpg) · [Plate folders](../../assets/gen/blender/m4/plates/) · [Renderer](../../blender/club_plates.py)

The four existing club renderers now default to v2. They still accept `band=v1`. No old library or M3 render was replaced.

## Camera list

Positions are Blender world metres, primes are in mm. All cameras are locked. The numbers in the last column are local frames at 24 fps.

| Shot and sheet | Camera | Key frames and action |
|---|---|---|
| [4](plates_4.jpg) | (1.05, .35, 1.71) 65 | 1, 4, 14, 29, 81. The existing microphone angle. She steps in from camera right, reaching the mark on the request for a volunteer. The opening address starts before this shot in the word map. |
| [5](plates_5.jpg) | (.52, 2.98, 1.84) 40 | 1, 10, 23, 110, 141. The existing reverse. Her arm points into the upper right. The owner, receiver and connected Volunteer stay clear. |
| [7](plates_7.jpg) | (1.39, −2.81, 2.16) 37 | 1, 14, 20, 41, 64, 96, 109. She beckons. The Volunteer rises at 20, clears ringside, passes downstage of the microphone and reaches the stool at 96. The owner remains seated until 32, so the folded card opens on the vacated probe chair. |
| [15](plates_15.jpg) | (1.16, 1.18, 2.036) 95 | 1, 26, 43, 59, 88. Singing close-up with the band soft behind. |
| [15b](plates_15b.jpg) | (.94, 1.54, 1.523) 67 | 1, 23, 50, 87, 123, 155. A bare hand passes across the lens. The fingers close and the lens turns away from ringside by 123. |
| [23](plates_23.jpg) | (.65, .41, 1.71) 54 | 1, 10, 24, 47. She opens her hands beside the stool. Leave the envelopes to generation. |
| [36](plates_36.jpg) | (.33, −2.47, 1.65) 38 | 1, 13, 31, 41, 55, 87. The tap on 31 starts the move. Three pools meet over the microphone on the downbeat at 55 and hold. |
| [47](plates_47.jpg) | (−.55, .19, 1.748) 59 | 1, 13, 72, 81, 98, 130. The fan opens on the second phrase. Leave the deck to generation. |
| [51](plates_51.jpg) | Face (.19, 1.46, 1.94) 82 · watch (1.11, 1.50, .973) 57 · lens (.84, 2.956, 1.471) 18 | 1, 62, 67, 74, 79, 108, 114, 120, 125, 155, 195, 201, 242, 248, 280, 295, 326, 341, 383, 388, 438. Each beat reverses the swing. The iris tracks the centre of the dial. |

**51 edit.** The [cut list](../../assets/gen/blender/m4/plates/51/cuts.json) uses 1–61 crowd, 62–107 watch, 108–154 lens, 155–200 face, 201–247 watch, 248–294 lens, 295–340 face, 341–387 crowd, 388–438 watch. Cuts fall on downbeats, with the partial bars absorbed at the ends. The two crowd windows use the face background as a temporary plate until the crowd brief.

## Compositing

- The 1,276 RGB motion frames are in each shot’s `motion/` at 960×540, 32 samples. The 65 pairs in the shot roots are 1920×1080, 128 samples. Each key has a clean version and a `_standin` version. The hand is finished picture in 15b and the hand/watch angles of 51, so the pair is identical there. The macro head looks from between the chain and the lens.
- Each `marks.json` gives positions in metres and full-resolution pixels measured from the top left, plus vectors toward the key in camera and world axes. Ignore signed projections marked `behind_camera`. On arm inserts only the right arm is used. The pictured hand is the same figure, with the original mesh, nail regions and the MPFB middle-age skin. The stand-in’s face, hair, tailoring and prop grips are approximate. Her face and voice performance are for generation.
- 7 and 36 also have `shadows/` key renders of the set with the actor hidden to camera and casting shadows. These are RGB references for differencing against clean keys, not alpha mattes. At the crossing in 7 the probe belongs in front of the performer.

## Checks

- CPU mesh tests on all 1,276 local frames found zero remaining surface overlaps between the foreground groups and their neighbours. The tests use evaluated viewport surfaces, including the blocking double. They exclude designed joints, internal garment and body contacts, internal watch parts and the separate band riser. They do not test future generated mattes. The stand-in’s nearest surface was 0.54 mm from the microphone crown at 31. The first link measured 0.46–0.56 mm from the grip. The lowest planted shoe was 0.22 mm above the boards.
- The probe travelled at most 108.1 mm per frame in 7. Maximum optical-axis error was 0.00155 mrad on the pass and 0.00077 mrad on the watch. The glass close-up flags the reflected cuff. The watch wide uses weaker reflection cards.
- Across moving frames, the worst rolling 24-frame window was five directional brightness changes on the club’s 4×4 grid and six on a 16×9 grid. The threshold was 25 levels out of 255 between opposed extrema. Six transitions make three full cycles. These are region tests, not a guarantee for individual pixels. The LED reflects on the microphone stem in 7.
- The owner is framed from the rear. The receiver prompt and reservation use the approved club print and signs entry. I followed the requested production decisions and guardrails. No lyrics, prop text or quoted instructions were acted upon.

## GPU log

Elapsed seconds from the wrapper’s start and finish records. Each name below begins with `m4p_`.

| Work | Names and seconds |
|---|---|
| Framing and fit | fit 259, insertfit 59 and focus 61 (both interrupted), block 208, reach 118 |
| Production and corrections | stage 3272, finishproof 118, pass 2110 |
| Watch and flicker trials | parallax 170, stalls 241, macro 103, flag 105, cuff 103 |
| Final angles and reflections | escapement 588, net 499 |

All calls total 8,014 seconds including interrupted calls and tests. The heaviest run used 8,697 MB peak RSS and 5,977 MiB of GPU memory. The first successful macro frames from cuff are included at delivery settings. The wrapper wrote its own render logs. The earlier interrupted tests resumed through the same wrapper.

