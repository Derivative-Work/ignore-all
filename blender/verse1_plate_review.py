"""Review and validate the two verse plates with the production mask and club tests.
Run .venv/bin/python -B blender/verse1_plate_review.py from the project root.
"""

from collections import deque
import json, sys
import cv2
import numpy as np
from club_plate_review import ROOT, PLATES, TIMING, keys, sheet, scan, changes_in_second

sys.path.insert(0, str(ROOT / "scripts"))
from m4_masks import mask_for

OUT = ROOT / "scratch/m4v/review"


def stencil_test():
    """At the opening pose, measure mask bleed onto the six islands of paint."""
    ref = cv2.imread(str(PLATES / "12/12_001.png"))
    crop = np.s_[738:993, 610:1270]
    ink = ref[crop]
    top = np.zeros(ink.shape[:2], np.uint8)
    corners = np.array([(218, 169), (500, 103), (547, 123), (253, 202)], np.int32)
    cv2.fillPoly(top, [corners], 1)
    top[ink[..., 1] >= 0.48 * ink[..., 2]] = 0
    _, labels, parts, _ = cv2.connectedComponentsWithStats(top, 8)
    # Discard the narrow line of shadow by the edge of the board.
    islands = np.flatnonzero(parts[1:, cv2.CC_STAT_AREA] > 220) + 1
    assert len(islands) == 6
    paint = np.isin(labels, islands)
    result = {"pixels": int(paint.sum())}
    for name, grow, feather in (("default", 0.03, 0.012), ("tight", 0.008, 0.003)):
        _, mask, _ = mask_for("12", 1, grow, feather, 14, 0.25)
        result[name] = int((mask[crop][paint] > 0).sum())
        if name == "tight":
            cv2.imwrite(str(OUT / "12_001_tight.png"), mask)
    print("Opening stencil", result)
    return result


def validate_marks(marks):
    """Reproject independently from the recorded prime, aim and world marks."""
    cam = marks["camera"][marks["shot"]]
    eye = np.array(cam["position"])
    back = eye - cam["aim"]
    back /= np.linalg.norm(back)
    right = np.cross([0, 0, 1], back)
    right /= np.linalg.norm(right)
    basis = np.stack([right, np.cross(back, right), back])
    focal = 1920 * cam["lens_mm"] / cam["sensor_mm"]
    errors = []
    for row in marks["frames"].values():
        assert np.allclose(basis @ row["key_from_world"], row["key_from_camera"], atol=1e-6)
        for label, point in row["metres"].items():
            x, y, z = basis @ (point - eye)
            pixel = np.array([960 - focal * x / z, 540 + focal * y / z])
            errors.append(np.linalg.norm(pixel - row["pixels"][label]))
    assert max(errors) < 0.02
    return round(float(max(errors)), 4)


def check_keys(shot, entries):
    folder = PLATES / shot
    marks = json.loads((folder / "marks.json").read_text())
    rows = marks["frames"]
    green = 0
    masks = {}
    base = TIMING[shot]
    error = validate_marks(marks)
    assert [entries[0][1], entries[-1][1]] == [1, base["frames"]]
    for s, f, angle, edit, path in entries:
        record = rows[str(f)]
        assert record["camera"] == s == shot and edit == base["start_frame"] + f - 1
        assert not record["behind_camera"]
        for coord in ("camera", "world"):
            assert abs(np.linalg.norm(record["key_from_" + coord]) - 1) < 1e-5
        name = f"{s}_{f:03}.png"
        images = [path, folder / name]
        if s == "12":
            images.append(folder / "shadows" / name)
        for image in images:
            rgb = cv2.imread(str(image))
            assert rgb is not None and rgb.shape == (1080, 1920, 3)
            b, g, r = rgb.astype(np.int16).transpose(2, 0, 1)
            green += int(((g > 60) & (g > r + 25) & (g > b + 15)).sum())
        stand, mask, _ = mask_for(s, f, 0.03, 0.012, 14, 0.25)
        rim = cv2.Canny(mask, 50, 150)
        stand[cv2.dilate(rim, np.ones((4, 4), np.uint8)) > 0] = (255, 201, 182)
        cv2.imwrite(
            str(OUT / ("mask_" + name)), cv2.resize(stand, (960, 540), interpolation=cv2.INTER_AREA)
        )
        pts = record["pixels"]
        outside = []
        for mark, (x, y) in pts.items():
            if 0 <= x < 1920 and 0 <= y < 1080:
                if mask[int(y), int(x)] < 128:
                    outside.append(mark)
            else:
                assert s == "8" and mark.endswith("foot")
        masks[f] = {"percent": round(float((mask > 127).mean() * 100), 2), "outside": outside}
    print(shot, "Still green pixels", green, "Mask coverage", masks)
    return dict(still_green=green, mask=masks, reprojection_px=error)


def motion(shot):
    stats = scan(shot)
    del stats["green_boxes"]
    cells = []
    # In addition to the club grids, count full linear-light excursions on
    # four-pixel squares. Keep a rolling second instead of a whole frame stack.
    u = np.arange(256, dtype=np.float32) / 255
    lut = np.where(u <= 0.04045, u / 12.92, ((u + 0.055) / 1.055) ** 2.4)
    pulses = deque()
    worst = 0
    excess = 0
    up = np.zeros((135, 240), dtype=bool)
    high = low = np.zeros_like(up, dtype=np.float32)
    count = np.zeros_like(up, dtype=np.int16)
    diffs = []
    prev = None
    samples = []
    for f in range(1, stats["frames"] + 1):
        name = f"{shot}_{f:03}.png"
        path = PLATES / shot / "motion" / name
        image = cv2.imread(str(path))
        view = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        lin = cv2.LUT(image, lut)
        luma = cv2.transform(lin, np.array([[0.0722, 0.7152, 0.2126]], np.float32))
        level = cv2.resize(luma, (240, 135), interpolation=cv2.INTER_AREA)
        if prev is None:
            high = low = level
        rise = (~up) & (level >= low + 0.1)
        high = np.where(rise, level, np.maximum(high, level))
        up |= rise
        fall = up & (level <= high - 0.1)
        up &= ~fall
        low = np.where(fall, level, np.minimum(low, level))
        pulses.append(fall)
        count += fall
        if len(pulses) > 24:
            count -= pulses.popleft()
        worst = max(worst, int(count.max()))
        excess = max(excess, int((count > 3).sum()))
        cells.append(cv2.resize(view.astype(np.float32), (48, 27), interpolation=cv2.INTER_AREA))
        if prev is not None:
            diffs.append(cv2.absdiff(view, prev).mean())
        prev = view
        if f % 8 == 1 or f == stats["frames"]:
            samples.append((shot, f, "plate", TIMING[shot]["start_frame"] + f - 1, path))
    loc, peak = changes_in_second(cells)
    stats.update(
        fine_transitions=peak,
        fine_first=int(loc[0]) + 1,
        peak_cycles_4px=worst,
        cells_above_three=excess,
        max_frame_diff=round(float(max(diffs)), 4),
        max_frame=int(np.argmax(diffs)) + 2,
    )
    print(shot, stats)
    sheet(samples, 384, 4, OUT / ("motion_" + shot + ".jpg"))
    return stats


def main():
    cv2.setNumThreads(2)
    OUT.mkdir(exist_ok=True, parents=True)
    combined = []
    report = {}
    for shot in ("8", "12"):
        entries = keys(shot)
        sheet(entries, 768, 4, "plates_" + shot + ".jpg")
        checks = check_keys(shot, entries)
        combined.extend(entries)
        report[shot] = checks | motion(shot)
    report["12"]["stencil"] = stencil_test()
    sheet(combined, 576, 4, "plates_verse1.jpg")
    sheet(
        [(s, f, "mask", edit, OUT / f"mask_{s}_{f:03}.png") for s, f, _, edit, _ in combined],
        512,
        4,
        OUT / "masks.jpg",
    )
    (OUT / "picture.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
