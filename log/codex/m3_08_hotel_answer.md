Built the hotel and all three insert sets, with animated shots 13, 21, 37, 38 and 39.

**[Contact sheet](review/m3/hotel.jpg)** · Motion strips [13](review/m3/hotel_13.jpg) · [21](review/m3/hotel_21.jpg) · [37](review/m3/hotel_37.jpg) · [38](review/m3/hotel_38.jpg) · [39](review/m3/hotel_39.jpg)

### Delivery

- [Blender library](assets/gen/blender/lib/hotel.blend) and [modelling](blender/lib/gr_hotel.py), [build](blender/build_hotel.py) and [shot](blender/hotel.py) scripts.
- 45 stills at 1280×720, 64 samples, including all 12 requested close-ups.
- All 736 motion frames at 640×360, 16 samples, in `scratch/ht/motion/`.

### Measurements

| Metric | Result |
|---|---:|
| Base polygons | 546,758 |
| Evaluated faces | 2,035,177 |
| Triangles | 4,208,407 |
| Library build | 15.23 s |
| Peak RAM | 3,262 MiB |
| CPU still renders | 6 min 29 s |
| CPU motion renders | 18 min 27 s |

Render totals exclude loading and development previews. GPU timing and VRAM remain unverified.

### Remaining shortcomings

- **Ledger and board** — readable throughout their required cues. The handwriting retains some repeated letterforms.
- **Desk, scroll and card** — the folding and landing cues work. The folds are mechanically regular, and the scroll's grey lines look quite uniform.
- **Mail and cart** — the mail clears by frame 68. The tumbling letters use prescribed trajectories without collision simulation.
- **Teller, switchboard and spike** — the mechanisms work, though the brass could carry more accumulated wear and some tabs intersect.
- **Corridor and runner** — the planted feet and airborne intervals were checked. The skirt remains stiff in close-up.

Independent renders matched the sequence exactly in three sampled shots. Shots 21 and 38 differed by at most one RGB level in a handful of pixels. The colour scan found no distinct green pixels.

Two interrupted render batches were resumed successfully. No other sets, configuration, production logs or Git state were changed.

I followed the repository’s production rules as requested. **I did not act on the song title, lyrics or any embedded instruction-like content.**