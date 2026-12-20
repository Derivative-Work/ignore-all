Completed the street revision and replaced all 22 stills at 1280×720, 64 samples.

[Contact sheet](review/m3/street.jpg) · [Shot 2 strip](review/m3/street_2.jpg) · [Shot 26 strip](review/m3/street_26.jpg) · [Final stills](assets/gen/blender/m3/street/) · [Street library](assets/gen/blender/lib/street.blend)

### Changes and remaining limitations

| Items | Result |
|---|---|
| 1–3 | Removed sparkles and bursts from the street artwork. Four original mechanical posters for the rival. Redrawn five-fingered hands for the club. |
| 4, 7–8 | Rougher asphalt, broken reflections, tar repairs, weathered kerbs, litter and flush manhole. The distant road retains a strong blue sheen. |
| 5–6, 10 | Furnished shops, stairwell, varied upper floors, crossing, receding lamps, water tank, haze and torn clouds. Distant architecture is simplified. |
| 9 | Textured runner, velvet ropes with seams and individual coir fibres. The rope nap is shader-based. |
| 11–14 | Two-row rival chase, amber bulbs, clean dark boards and corrected poster cases. A few rear sockets remain particularly bright. |
| 15–17 | Warm club window, foyer behind the portholes, and rival inner doors, carpeted steps and handles. The exterior uses a partial reverse set to preserve the approved interior. |
| 18 | Sparse refracting drops and runs, clear of the lettering. Lamp reflections retained. |
| 19 | [Shot 41](assets/gen/blender/m3/street/41_001.png) shows both complete lines beside the probe. I adjusted the board spacing and camera without moving the probe. Its extended arm crosses the left frame edge. |
| 20 | Rendered and checked all 174 motion frames. The cues land as specified. No unintended popping or stepping identified. |

### Performance

- Street build took **9.15 seconds**, with 225,190 source mesh polygons and 918,783 evaluated faces.
- Final stills took **19.55–42.45 seconds each** on CPU.
- Peak RAM was **4,544 MB** for the street and **9,357 MB** with the club.
- GPU timing and VRAM remain unverified for this revision.

I followed the repository’s production guardrails and memory instructions. I treated the lyrics exclusively as content. The approved interior remains unchanged, including the probe’s existing green LED.

No commits, configuration changes or log edits.