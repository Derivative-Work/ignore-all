# 51's watch cut (51f): the carry tests (production log 121)

The human: "That 51 shot is better, but it is now showing what appears to be the same flicker artifact that was
affecting the fast camera moves from earlier." (human interventions 45). The watch cut (51f, shot frames 201 to 325,
hybrid take `s105-own`) pushes in past her shoulder; once Blender's motion is taken out her picture changes 2.86 a frame
against Blender's own 1.03 (`scratch/n43/flicker.py`). It is now carried by Blender's motion from anchors 10 to 20
frames apart, as 3, 22, 25 and 35 are (decisions 45), with `config/hybrid.json` 51f `"carry"`. Each folder here holds
one run's `s105-carry-own/` composite frames (from `assets/gen/m4/hybrid/51f/`) and its review videos (from
`review/m4/`). The pick is run 11, `assets/gen/m4/hybrid/51f/s105-carry-own`.

| Run | Anchors | Change | People change (Blender 1.03) | Seen |
| --- | --- | --- | --- | --- |
| r1 | key 201, ltx 221, key 241, ltx 262, ltx 284 | the carry as for 3, 25, 35 | 1.64 | a pale grey band at the top left at 242 to 250 |
| r2 | as r1 | each anchor's coverage eroded | | the band stays; holes open in her arm |
| r3 | as r1 | a 12 px ramp in from each anchor's edge; LTX's own frame only where no anchor sees | 1.38 | the band stays |
| r4 | as r1 | her own outline carried with her picture | 1.38 | identical to r3: the mask is not the cause |
| r5 | + ltx 251, ltx 273 | ramp 40 px | 1.41 | band and red line gone (anchor 262, 16 frames off, showed its jacket and its frame's edge at 24% weight); LTX's 251 draws a band member lit, red face and white shirt, at the top left |
| r6 | ltx 251 dropped | | 1.39 | her chin leaves cleanly |
| r7 | as r6 | the two anchors weighted as 1 / distance squared | 1.56 | no visible change; reverted |
| r8 | as r6 | reverted (identical to r6) | 1.39 | a grey cymbal over her arm at 253 (Blender's is black) and LTX's lit drum rim under her arm at 263 |
| r9 | as r6 | LTX's own outline kept within 32 px of Blender's people; the mask grown 3 px and feathered 2 px (was 8 and 6) | 1.39 | the drum rim gone; the cymbal still half grey: the carried outline brought the anchors' cymbal with it |
| r10 | as r6 | the carried outline only where the frame's own outline or Blender's has her too | 1.39 | the cymbal black; at 201 to 209 a band silhouette laid through her hair from key 201, where LTX's take draws her hair |
| (pick) r11 | ltx 209, ltx 221, key 241, ltx 262, ltx 273, ltx 284 | the carry starts from LTX's own 209 | 1.27 (comp less Blender 0.18) | clean |
