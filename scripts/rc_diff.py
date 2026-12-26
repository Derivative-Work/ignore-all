#!/usr/bin/env python3
# Per-frame mean absolute difference between two release candidates, at 192x108 grey, grouped by shot.
import subprocess, sys, json, numpy as np
a, b = sys.argv[1], sys.argv[2]
W, H = 192, 108
def dec(p):
    return subprocess.Popen(["ffmpeg","-v","error","-i",p,"-vf",f"scale={W}:{H}:flags=area,format=gray","-f","rawvideo","-"],stdout=subprocess.PIPE)
pa, pb = dec(a), dec(b)
d = []
while True:
    x = pa.stdout.read(W*H); y = pb.stdout.read(W*H)
    if len(x) < W*H or len(y) < W*H: break
    d.append(np.abs(np.frombuffer(x,np.uint8).astype(np.int16)-np.frombuffer(y,np.uint8)).mean())
d = np.array(d); np.save("scratch/tmp/rc_diff.npy", d)
m = json.load(open("timing/map.json"))
shots = m.get("shots", m)
rows = []
for s in (shots if isinstance(shots, list) else shots.values()):
    sid = s.get("id"); st = s.get("start_frame", s.get("start")); n = s.get("frames", s.get("duration_frames"))
    if sid is None or st is None or n is None: continue
    seg = d[st:st+n]
    if len(seg): rows.append((st, sid, n, seg.mean(), seg.max()))
print("frames", len(d))
for st, sid, n, mn, mx in sorted(rows):
    flag = " <--" if mx > 0.5 else ""
    print(f"{sid:>5} {st:5d} {n:4d}  mean {mn:6.3f}  max {mx:6.3f}{flag}")
