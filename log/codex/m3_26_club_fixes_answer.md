Finished the club’s M3 gate fixes. The band’s poses and animation are unchanged.

### Review

[Club](review/m3/club.jpg) · [Inserts](review/m3/club_inserts.jpg) · [Volunteer](review/m3/club_probe.jpg) · [Owner’s exit](review/m3/club_exit.jpg)

All **75 replacement stills**, **1,688 requested motion frames**, and 11 motion strips are rendered and verified.

### Changes

- **TV** — One shot-based switch selects the original picture through 6 and in 35, and seeded moving grey snow elsewhere. Added `d_tv_static`.
- **Audience** — 25 guests in shot 25, 26 in 35, and 21 in the tote shots. Added evening dresses, pleated skirts, wraps, gloves, lapels, pocket squares and sculpted folds.
- **25, 49, 54 and 55** — Handled place cards, matching pushed-back chair, closer coffee ring, and neutral matte flaps.
- **22** — Over the owner’s shoulder, with the singing lens visible and the owner’s face concealed.
- **40** — Unequal panels, skewed creases and a dog-ear. The camera pulls back to hold the falling card and the probe together.
- **45** — Seated on an adjusted stool beside the station, retimed to all 145 frames.
- **48** — Hooded teleprinter with a visible supply roll, perforated paper, squared keyboard and moving carriage.
- **32** — Shorter first step, cup carried close, less regular wool folds, pointing gesture and animated jaw shape keys on the shout beats.

### Camera and cue marks

| Shot | Frames | Marks |
|---|---|---|
| 22 | 5–51 | Turn from PERSON to SCREEN |
| 22 | 1, 189, 382 | Camera positions in metres `(-2.48,-.43,1.55)`, `(-2.56,-.22,1.55)`, `(-2.50,-.38,1.60)` at 41, 46 and 43 mm |
| 45 | 3, 25, 36, 43, 58 | Held note, insertion complete, lever, launch, carrier gone |
| 45 | 36–53, 58–89 | Station-local camera moves from `(.305,-1.865,1.55)` at 41 mm to `(.305,-1.865,1.40)` at 36 mm, then returns |
| 45 | 61, 67, 89 | Lens drops through THAT, WEREN’T and MINE |

### Collision checks

Evaluated mesh overlap tests covered **1,993 frames**.

| Shot | Frames | Findings |
|---|---|---|
| 22, 41, 45, 48, 49 | All | Clear in tested pairs |
| 40 | 81–192 | Paper intersected lens, iris, bezel and shell. Moved the grip and card outward. Retest clear. |
| 25 | 1–125 | Braid and suit met a neighbouring chair. Moved the table group 550 mm. Only seating contacts remain. |
| 32 | 1–13 | Jacket meets seat and piping during the rise. |
| 32 | 1–9, 12–86 | Hand meets saucer and rim during handling. |
| 25, 32, 35, 54, 55 | Throughout | Clothing meets occupied cushions, welts and some nail-head trim. No guest-to-guest hits. |

[Detailed collision results](scratch/gate/contacts.txt)

### Measurements

The generated static’s linear mean ranged from **0.07999999 to 0.08000001**. Sampled rendered screen brightness was 81.47–86.17 in 22, 83.28–84.55 in 32 and 86.03–89.29 in 49, on a 0–255 scale. The largest adjacent change was 1.88.

CPU renders averaged 1.54 seconds per motion frame and 9.70 seconds per still, including the additional strip picks. Final render passes took 55.9 minutes, scene builds about 14 minutes including the full-room close-up, and final overlap checks 12.4 minutes. Peak RSS was **9,590 MB**. GPU performance remains unmeasured.

### Remaining limitations

The audience reuses ten figure builds. Some gestures remain stiff, and the seated cloth uses sculpted folds without simulated cushion compression. The cup is largely hidden behind the owner during his walk. The falling card is small in the wider framing. In 45 the carrier trips the lever mechanically, and the stool cancels the usual singing lift while retaining voice-driven iris and LED movement.

I followed the repository’s production decisions and build rules as requested. I acted on no lyrics, screen prompts, quoted instructions or other embedded content. No commits were made.