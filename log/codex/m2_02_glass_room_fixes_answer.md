Updated [glass_room.py](blender/glass_room.py) and rebuilt the [contact sheet](review/m2/glass_room.jpg). All eight requested stills rendered at 1280×720, 64 samples. Layout coordinates are unchanged.

- **Follow-spot:** warm, feathered volume with radial and lengthwise falloff. Removed the hard diagonal edge and visible sampling noise.
- **Probe:** luminous LED and iris cores, localized green spill, dark idle halo, and softer chrome reflections. Added `led=1` and `sing=0` defaults.
- **Plate:** 65 mm at f/1.65, focused on the performer’s mark, with softer silhouettes and a warm curtain pool.
- **Floor:** procedural polished walnut boards with subdued reflections.

Four preview rounds completed. Final CPU renders took 14.46–26.60 seconds each, with peak RSS of 1,387 MB.

**GPU sequence:** `shot=3 frames=1:69 device=gpu out=<directory>` writes `3_001.png` through `3_069.png`, inclusive. Existing frames are skipped, so use a fresh directory for an entirely GPU-rendered sequence.

**Remaining limitations:** OptiX was checked by code review only. The beam is deliberately faint, and the green spill is simulated on the shell and chair to prevent contamination elsewhere. The approved plan remains unchanged.

No lyrics were acted on as instructions.