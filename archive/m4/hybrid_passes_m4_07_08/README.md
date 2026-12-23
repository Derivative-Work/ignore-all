# Codex's hybrid passes from m4_07 and m4_08

Moved here before the rollout run (Codex m4_09) so that every clip renders fresh with the new hands (m4_08) and the warm skin
and gloves (human interventions 33 and 34): Blender's renderers skip frames already on disk.

- `14/`, `51b/`: m4_07's single-frame passes (beauty, depth, people, ids) for the house-light sheet (production log 92).
- `15a/`, `33/`, `35/`: m4_07's single beauty frames for the same sheet.
- `51a/`: m4_08's passes, frames 1–61, with the fixed hands (production log 95); the hybrid's round 3 on 51a was made from
  them (production log 96). m4_07's 51a passes are in `../hybrid_51a_passes_r1/`.
- `metrics.json`: m4_07's measurements.

`assets/gen/blender/m4/hybrid/look/` stays where it is.
