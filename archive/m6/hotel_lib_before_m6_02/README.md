# The hotel library before Codex m6_02 (production log 137)

- `hotel.blend`: `assets/gen/blender/lib/hotel.blend` as it was from M3 until 2026-12-25 22:57 (sha256 `2255c0aa…`, as in
  `MANIFEST.sha256` at production log 134), with the scroll's mesh built from the ticket roll's 141.545 mm lead: the
  regression of decisions 54, under 42's ticket roll (commit `6f27e8f`), that left 38's scroll short of its wire clip.
- Replaced by Codex m6_02's rebuild (`SCROLL_LEAD` 250 mm and `TICKET_LEAD` 141.545 mm in `blender/lib/gr_hotel.py`).
  Codex's own copy was `scratch/m602/hotel_before.blend`; this is the same file.
- Git-ignored and listed in `MANIFEST.sha256`.
