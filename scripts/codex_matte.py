"""Refine picked M4 SAM tracks into straight foreground and opacity, then compare on the edit plates.

timeout 1800 scripts/capped.sh 18 .venv/bin/python -I scripts/codex_matte.py 7 8 47 50
"""
import sys
sys.dont_write_bytecode = True
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'

import argparse
import json
import resource
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m4_composite as comp

ROOT = comp.ROOT
OUT = ROOT / 'assets/gen/m4/matte'
REVIEW = ROOT / 'review/m4'
SHOTS = '7 8 47 50 4 12 15 23 29 36'.split()
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
cv.setRNGSeed(json.loads((ROOT / 'config/seeds.json').read_text())['main'])


def picks(shot):
    names = json.loads((ROOT / 'config/picks.json').read_text())['takes']
    for key in (['29_open', '29'] if shot == '29' else [shot]):
        stem = names['m4_' + key]
        folder = comp.LONGCAT if '720p' in stem else comp.CLIPS / ('m4_' + shot)
        yield folder / (stem + '.mp4')


def blur(x, s):
    return cv.GaussianBlur(x, (0, 0), s)


def unit(x):
    return x.clip(0, 1)


def byte(x):
    return np.rint(x).clip(0, 255).astype(np.uint8)


def dot(a, b):
    return np.einsum('ij,ij->i', a, b)


def disc(n):
    return cv.getStructuringElement(cv.MORPH_ELLIPSE, (n, n))


def close(a, n, hole):
    # Match comp.clean's 4-connected hole test. Exterior includes every border.
    m = cv.morphologyEx(a, cv.MORPH_CLOSE, disc(n))
    _, labels, stats, _ = cv.connectedComponentsWithStats(1 - m, connectivity=4)
    fill = (stats[:, cv.CC_STAT_AREA] < hole).astype(np.uint8)
    fill[labels[[0, -1]]] = 0
    fill[labels[:, [0, -1]]] = 0
    fill[0] = 1
    return fill[labels]


def baseline(s, m, im):
    a = close(m, 11, 1500)
    if s == '7':
        a = comp.legs_only(a.astype(bool), im).astype(np.uint8)
    return blur(cv.erode(a * 255, np.ones((3, 3), np.uint8)), 1.5)


def last(mask):
    return mask.shape[1] - 1 - np.argmax(mask[:, ::-1], axis=1)


def anchor(s, im, m, x0, y0):
    """Repair ownership before building the narrow trimap. Coordinates are in the raw take."""
    y, x = np.ogrid[y0:y0+m.shape[0], x0:x0+m.shape[1]]
    m = close(m, 3, 60)
    if m[-8].any():
        m[-5:] = m[-6]
    if s in ('23', '47', '29'):
        # Interior seams around envelopes, playing cards and the two barrels of the glasses.
        solid = close(m, 9, 1200)
        if s == '29':
            region = (y > 425) | ((x > 430) & (y < 370))
        else:
            region = (y > 210) & (y < (515 if s == '47' else 410))
        m = np.where(region, solid, m)
    if s == '47':
        # SAM grows and shrinks across the black bass on either side of the ivory tails.
        # Follow the outermost lit sleeve / jacket, bridging the shadow under her right cuff.
        lit = (im[:, :, 1] > 19) & (m > 0)
        # The shadow under the satin is warmer than the black bass. Follow
        # it down to the diagonal fold without cutting off the tip of the cuff.
        shadow = (x > 504) & (y < 550) & (im[..., 2] > 20) & (im[..., 2] < 110)
        shadow &= (im[..., 1] > 4) & (m > 0)
        left, right = np.argmax(lit, axis=1) + x0, last(lit | shadow) + x0
        left = ndi.median_filter(left, 5)
        right = ndi.median_filter(right, 5)
        right = np.maximum(right, np.interp(y[:, 0], [510, 555, 580, 665, 690, 720],
                                            [517, 516, 520, 541, 550, 558]))
        m[(y >= 505) & ((x < left[:, None] - 1) | (x > right[:, None] + 1))] = 0
        m = close(m, 5, 250)
    if s == '23':
        # A player's foot merges with her trousers at the very bottom of the image.
        hem = np.median(last(m)[665-y0:685-y0]) + x0
        m[(y > 684) & (x > hem - .1 * (y - 675))] = 0
    if s == '50':
        # Continue the opaque trousers to the crop. SAM often finds a false
        # edge across black fabric just below the hem, especially at the end.
        hem = np.median(last(m)[689-y0:694-y0]) + x0
        m[(y >= 692) & (x >= 440) & (x <= hem-13)] = 1
    if s == '4':
        # The gap through the bent arm is black on black in the generated take.
        # Keep the visible ivory edge even when the tracker fills the gap.
        lit = (im[:, :, 1] > 40) & (m > 0) & (x < 830)
        gaps = (y > 440) & (y < 657) & (x < (last(lit)+x0)[:, None]) & (x > 728)
        m[gaps & (im[:, :, 2] < 14)] = 0
        # In the first gesture the black gap joins the players behind
        # her fingers. Bound it by the silhouette at the jacket hem.
        m[(y >= 655) & (x > 1018) & (im[..., 2] < 16)] = 0
    if s == '7':
        # Interpolate the dark trouser contour across a patch of footlight flare.
        gray = cv.cvtColor(im, cv.COLOR_BGR2GRAY)
        hem = np.where(((gray > 155) & (m > 0)).sum(1) >= 18)[0][-1] + y0
        leg = np.median(last((gray < 14) & (m > 0))[430-y0:440-y0]) + x0
        flare = (x >= 889) & (y >= hem-6) & (y < 430)
        pants = flare & ((gray < 110) | (y > hem + 1))
        m[pants] = (x <= leg + .055 * (430-y))[pants]
        # Remove the flare from the *colour* too. Use the same row of unlit fabric.
        cloth = blur(im[:, 881-x0:891-x0].mean(1).astype(np.float32), 1.2)
        cloth[:hem+4-y0] = cloth[hem+4-y0]
        w = unit((gray.astype(np.float32)-11)/10) * unit((142-gray.astype(np.float32))/40)
        w = np.maximum(w, (y >= hem+3) * unit((x-890)/10))
        w *= unit((x-889)/9)*unit((y-hem+6)/4)*unit((438-y)/11)*(x <= leg+7)
        im[:] = byte(im + w[..., None] * (cloth[:, None, :] - im))
    if s == '36':
        # Project the visible leg edge down through the fade into the floor.
        left = np.median(np.argmax(m[547-y0:556-y0], axis=1))+x0
        m[(y >= 552) & (y < 615) & (x >= left + (y-552)*.10) & (x < 706)] = 1
    return m


def background(frames, masks):
    """Robust colour of the uncovered room. Reject moving shadows and players later."""
    indices = np.linspace(0, len(frames)-1, min(36, len(frames)), dtype=int)
    valid = [cv.dilate(masks[k], disc(11)) == 0 for k in indices]
    n = np.sum(valid, axis=0, dtype=np.float32)
    avg = sum(frames[k].astype(np.float32) * v[..., None] for k, v in zip(indices, valid))
    avg /= np.maximum(n, 1)[..., None]
    support = np.zeros_like(n)
    total = np.zeros_like(avg)
    for k, v in zip(indices, valid):
        err = np.max(np.abs(frames[k] - avg), axis=2)
        w = v / (1 + (err / 12)**2)
        support += w
        total += w[..., None] * frames[k]
    return total / np.maximum(support, .01)[..., None], unit(support / 3) * unit(support / (.7*n + .1))


def extend(im, known, r, idx):
    w = known.astype(np.float32)
    density = blur(w, r)[idx]
    color = blur(im * w[..., None], r)[idx] / np.maximum(density[:, None], 1e-7)
    return color, density


def samples(im, d, idx):
    """Normalized diffusion from inside one side of a trimap, including narrow fingers."""
    far, wf = extend(im, d >= 4.1, 4.5, idx)
    near, wn = extend(im, d >= 2, 2.55, idx)
    mix = unit((wn - .001) * 190) * (1 - .32 * unit(wf * 12))
    est = far + mix[:, None] * (near - far)
    missing = (wf < .0001) & (wn < .005)
    if np.any(missing):
        thin, _ = extend(im, d > 0, 3, idx)
        est[missing] = thin[missing]
    return est


def solve(s, im, m, room, x0, y0):
    """Fit I = alpha F + (1-alpha) B around the silhouette in video code space."""
    d = cv.distanceTransform(m, cv.DIST_L2, 5) - cv.distanceTransform(1-m, cv.DIST_L2, 5)
    idx = np.nonzero(np.abs(d) <= 8)
    y, x = idx[0]+y0, idx[1]+x0
    dist = d[idx]
    raw = im.astype(np.float32)
    c = raw[idx]
    f = samples(raw, d, idx)
    b = samples(raw, -d, idx)
    if room is not None:
        ref, trust = room[0][idx], room[1][idx]
        # Textured poster edges need the uncovered *same* pixel. Elsewhere
        # veto disagreement with this frame, especially near the moving band.
        db = ref-b
        consistency = 1/(1+dot(db, db)/550)
        if s == '50':
            consistency[(x >= 590) & (y > 355)] = 1
        b += (trust*consistency)[:, None] * db
    soft = blur(m.astype(np.float32), 1.55)
    prior = soft[idx]
    # The thin stretched fingers and moving fingertips at the poster often have
    # no interior 4 px away from the boundary. Include a skin-colour estimate.
    if s == '50':
        hand = (x > 605) & (y > 355) & (y < 622)
        skin = np.array([99, 146, 221], np.float32)
        is_skin = unit((f[:, 2]-f[:, 1]-26)/30) * unit((f[:, 2]-104)/62)
        f += (hand * (1-is_skin)*.83)[:, None] * (skin-f)
    v = f-b
    den = dot(v, v)
    proj = unit(dot(c-b, v) / (den+1))
    res = c-b-proj[:, None]*v
    err = dot(res, res)
    # Favour the colour line on clear transitions. Keep the spatial prior
    # where neither endpoint explains the observation or there is no contrast.
    conf = den / (den+310+4*err)
    conf *= 1/(1 + (err/(.05*den+680))**2)
    conf *= unit((6 - np.abs(dist))/3)
    # If crossing a background edge (e.g. the pegs of the bass), a second
    # transition in the outer trimap must not turn into a new fringe.
    conf *= 1 - .62 * unit((np.abs(proj-prior)-.26)/.66)
    if s == '50':
        conf[hand] *= .45 + .55 * unit((den[hand]-1200)/9000)
        prior[hand] = .4*prior[hand] + .6*blur(m.astype(np.float32), 1.05)[idx][hand]
    if s == '29':
        # Highly textured brass against the marquee. Keep SAM's ownership.
        prop = ((x > 435) & (y > 460)) | ((x > 470) & (y < 365))
        conf[prop] *= .48
    a = prior + conf * (proj-prior)
    # Clamp extrapolation far from the edge, retaining fine translucent structure.
    a = np.maximum(a, unit((dist-.65)/3.6))
    a = np.minimum(a, unit((4.25+dist)/3.6))
    alpha = m.astype(np.float32)
    alpha[idx] = a
    alpha = blur(cv.medianBlur(alpha, 3), .74)
    sy, sx = np.ogrid[y0:y0+m.shape[0], x0:x0+m.shape[1]]
    if s == '7':
        mix = unit((sy-358)/16)
        alpha += mix * (blur(m.astype(np.float32), .96)-alpha)
        conf[y > 368] = 0
        # A narrow slit through the bass reveals bright red curtain a few
        # pixels outside her sleeve. Solve the transition on jacket luminance.
        sleeve = unit((sx-917)/8)*unit((sy-228)/7)*unit((298-sy)/10)
        key = blur(unit((raw[..., 1]-91)/133), .84)
        alpha += sleeve * (np.minimum(alpha, key) - alpha)
    if s == '23':
        # Keep the fine slit of lit curtain between the trouser legs open.
        slit = (sy > 610) & (sx > 378) & (sx < 404)
        alpha *= 1 - blur(unit(im[..., 2].astype(np.float32)/150) * slit, .55)
    if s == '50':
        # The fine dark and light rules on the poster cross individual fingers.
        # Reduce their influence on the inferred skin colour.
        f[hand] = .45 * skin + .55 * f[hand]
        # The tracker bridges fingers, even at the poster's contrasting rule
        # and lettering. Recover subpixel coverage inside those false bridges.
        _, g, r = cv.split(raw)
        key = unit((r-64)/90) * unit((g-13)/35) * unit((r-g-24)/29)
        key = blur(key, .7)
        zone = unit((sx-622)/13) * unit((sy-354)/18) * unit((624-sy)/12)
        # The upward gesture instead overlaps the pale sleeve and her palm.
        # Use the key only during the lateral gesture and its motion blur.
        top = np.where(m[:, 610-x0:].any(axis=1))[0][0]+y0
        zone *= np.clip((top-445)/50, 0, 1) * unit((200-g)/40)
        alpha += zone * (np.minimum(alpha, key)-alpha)
        # Retain fine skin-coloured motion tails on the dark poster.
        strength = zone * unit((sx-644)/10) * unit((r-g-47)/21)
        alpha += strength * unit((blur(soft, 2.2)-.018)*7) * np.maximum(key-alpha, 0)*.72
    if s == '8':
        # Some generated frames contain bare curtain *inside* the cuff mask.
        # Key just the saturated red in this zone, keeping black fabric and skin.
        _, green, red = cv.split(im.astype(np.float32))
        zone = (sy > 350) & (sy < 500) & ((sx < 388) | (sx > 530))
        cloth = unit((red - green*3.2 - 28)/43) * unit((23-green)/11)
        cloth *= unit((477-sy)/18)
        alpha *= 1 - blur((zone * cloth).astype(np.float32), .85)
    if s == '36':
        # The take itself fades out into haze, leaving a stair step at SAM's cutoff.
        floor = blur(unit((im[..., 2].astype(np.float32)-17)/65), 2.5)
        alpha *= 1 - blur(floor, 1.) * unit((sy-531)/54)
    return alpha, (idx, b, f, conf)


def straight(im, a, model):
    idx, b, f, conf = model
    c = im[idx].astype(np.float32)
    op = a[idx][:, None]
    # Regularized inverse compositing. The local fabric/hair estimate carries
    # low-alpha pixels where division would amplify quantisation and codec noise.
    reg = (.28 + .55*(1-conf[:, None])) * (1-op)**2
    k = conf[:, None]
    est = c + (k*op*(1-op)*(c-b) + reg*(f-c)) / (op**2+reg+.00001)
    # Bound extrapolation on specular or textured edges, suppress colour inversions.
    lo = np.minimum(c, f) - 12
    hi = np.maximum(c, f) + 12
    est = np.maximum(lo, np.minimum(hi, est))
    est[:, 1] = np.minimum(est[:, 1], np.maximum(est[:, 0], est[:, 2]))
    fg = im.copy()
    fg[idx] = byte(est)
    return fg


def uncover_8(t):
    """Recover black cuffs where the generated curtain erases them. Both
    donors are from this take. The composite never receives the donor room.
    """
    def transfer(i, donor, src, dst, box, poly):
        x, y, w, h = box
        r = np.s_[y-t.y:y-t.y+h, x-t.x:x-t.x+w]
        # A local transform anchored at the elbow and wrist.
        mat = cv.getAffineTransform(np.float32(dst), np.float32(src))
        mat[:, 2] += mat[:, :2] @ [t.x, t.y] - [t.x, t.y]
        grid = cv.transform(t.grid[r], mat)
        patch = warp(t.ims[donor], grid)
        support = np.zeros_like(t.sam[donor])
        cv.fillPoly(support, [np.int32(poly)-[t.x, t.y]], 1)
        support &= t.sam[donor]
        cover = warp(blur(support.astype(np.float32), .65), grid)
        old = t.work[i][r]
        # Ease the transfer into the intact elbow, following its inner edge.
        _, g, rchan = cv.split(old.astype(np.float32))
        yy, xx = np.ogrid[y:y+h, x:x+w]
        if donor == 184:
            ox, oy = dst[0]
            # The erasure clips the inside of the ivory too.
            start = int(oy)-24-y
            span = np.flatnonzero((g[start] > 86) & (xx[0] < ox+42))
            inner = x+span[-1] if span.size else ox+23
            end = min(ox+32, inner+6)
            bound = inner + (end-inner)*unit((yy-oy+24)/18)
            bound += np.maximum(yy-oy+6, 0)*.61
            cover *= unit((bound-xx+1)/2)
            cover *= unit((yy-oy+24)/7)
            edge = unit((yy-oy+24)/15)
            # Stop at the join with the original fingers.
            cover *= unit((dst[2][1]+10-yy)/5)
        else:
            ox, oy = dst[1]
            start = int(oy)-37-y
            span = np.flatnonzero((g[start] > 22) & (xx[0] > ox-47))
            inner = x+span[0] if span.size else ox-25
            slope = unit((yy-oy+37)/21)
            bound = inner+(dst[0][0]-inner)*slope**1.45
            bound -= np.maximum(yy-oy+16, 0)*1.2
            cover *= unit((xx-bound+1)/2)
            cover *= unit((yy-oy+37)/9)
            edge = unit((yy-oy+37)/11)
        red = unit((rchan-1.9*g-13)/22)*unit((62-g)/30)
        blend = cv.dilate(red, disc(9))
        blend = np.maximum(red, blur(blend, 2))
        # Keep the original skin. Feather across the cloth to avoid tracing
        # the red cut in the take itself.
        skin = unit((rchan-g-34)/27)*unit((g-22)/27)
        if donor == 184:
            wrist = unit((dst[2][1]+10-yy)/10)
            blend = np.maximum(blend*(1-skin), edge*wrist)
        else:
            wrist = unit((grid[..., 0]+t.x-546)*.10 + (460-grid[..., 1]-t.y)/24)
            blend = np.maximum(blend*(1-skin), edge*wrist)
            if 121 <= i < 129:
                cover *= 1 - unit((patch[..., 2].astype(np.float32)-75)/40)*unit((grid[..., 1]+t.y-422)/12)
                cover *= np.clip((i-120)/4, .25, 1)
        wgt = cover * blend
        old[:] = byte(old + wgt[..., None] * (patch.astype(np.float32)-old))
        t.masks[i][r] |= cover > .45

    # Screen left. Frame 184 has a clear strip of satin down to the wrist.
    track = []
    for im in t.ims:
        arm = im[370-t.y:415-t.y, 280-t.x:360-t.x, 1]
        y = np.where((arm > 96).sum(1) > 6)[0][-1]
        x = np.where(arm[y-3] > 96)[0][0] + 280
        skin = im[440-t.y:490-t.y, 316-t.x:368-t.x, 1]
        v = np.where((skin > 69).sum(1) > 3)[0][0]
        u = np.where(skin[v+8] > 69)[0][0] + 316
        track.append((x, y+370, u, v+440))
    for i, (x, y, u, v) in enumerate(ndi.gaussian_filter1d(np.float32(track), .9, axis=0)):
        if i < 184:
            transfer(i, 184, [(295,402), (327,395), (337,457)],
                     [(x,y+1), (x+30,y-5), (u+3,v+3)], (280,350,99,132),
                     [(284,365), (340,365), (329,415), (345,455), (351,460),
                      (346,469), (330,474), (296,410)])
    # Screen right. Track the two ends of the sleeve opening and the wrist
    # during the hand-on-hip poses. Between them that cuff is already visible.
    marks = np.float32([
        [0,    568,400, 609,420, 550,450],
        [18,   567,400, 608,421, 549,449],
        [23,   565,407, 601,424, 554,460],
        [121,  579,417, 616,428, 570,478],
        [124,  578,405, 613,419, 564,460],
        [127,  577,394, 611,409, 557,447],
        [130,  581,383, 611,402, 547,435],
        [134,  584,383, 618,403, 550,435],
        [139,  588,397, 623,415, 559,449],
        [144,  570,399, 612,420, 550,451],
        [151,  565,402, 609,422, 549,451],
        [157,  577,402, 620,423, 554,455],
        [166,  588,403, 626,425, 558,456],
        [172,  585,400, 622,420, 555,451],
        [177,  560,398, 604,417, 546,446],
        [184,  552,396, 596,413, 544,445]])
    for i in t.frames:
        if 23 <= i <= 120:
            continue
        target = np.array([np.interp(i, marks[:, 0], p) for p in marks.T[1:]]).reshape(3, 2)
        if i < 23:
            # The forearm is foreshortened while the hand rests on her hip.
            foreshortening = min(1, (22-i)/4)
            target[0] += np.array([8, 3])*foreshortening
            target[2] += np.array([-1, -3])*foreshortening
        if 128 <= i < 177:
            target[2, 0] -= np.interp(i, [128, 133, 139, 145, 153, 160, 166, 172, 177],
                                      [0, 5, 10, 2, 0, 9, 12, 8, 0])
        transfer(i, 23, [(565,407), (601,424), (554,460)], target, (511,340,134,169),
                 [(540,437), (584,366), (625,376), (602,437), (566,483),
                  (553,470), (547,454)])


def uncover_47(t):
    """The player's arm sometimes covers her cheek or shoulder *in the take*.
    Extend ownership using the same visible edge at a nearby time. Keep eyes,
    nose, lips and the card action out of the transfer.
    """
    def region(x1, y1, x2, y2):
        return np.s_[y1-t.y:y2-t.y, x1-t.x:x2-t.x]

    for i in t.frames:
        if 25 <= i <= 71:
            # This shoulder barely translates. Align using the sloping part
            # next to the lapel that the player's hand never reaches.
            sl = region(344, 280, 353, 324)
            tip = lambda k: np.argmax(t.ims[k][sl][..., 1] > 150, axis=0)
            dy = int(np.median(tip(i)-tip(22)))
            dst = region(292, 289, 345, 330)
            src = region(292, 289-dy, 345, 330-dy)
            keep = t.masks[22][src] > 0
            weight = blur(cv.dilate(keep.astype(np.float32), disc(7)), 1.1)
            weight *= unit((np.arange(292, 345)-292)/6)*unit((345-np.arange(292, 345))/5)
            weight *= unit((330-np.arange(289, 330))/7)[:, None]
            patch = t.work[i][dst]
            patch[:] = byte(patch + (t.ims[22][src].astype(np.float32)-patch)*weight[..., None])
            t.masks[i][dst] |= (weight > .5) & keep

        if 16 <= i <= 107:
            continue
        donor = 21 if i < 16 else 106
        # Align to the bridge of the nose and visible eye. Fit the vertical
        # jaw movement separately so a sung vowel can move the chin.
        def shift(x1, y1, x2, y2):
            template = t.gray[donor][region(x1, y1, x2, y2)]
            haystack = t.gray[i][region(x1-16, y1-18, x2+16, y2+18)]
            fit = cv.matchTemplate(haystack, template, cv.TM_CCOEFF_NORMED)
            x, y = cv.minMaxLoc(fit)[3]
            return x-16, y-18

        dx, dy = shift(389, 130, 465, 191)
        _, chin = shift(405, 236, 455, 265)
        r = region(331, 131, 408, 265)
        grid = t.grid[r].copy()
        x, y = grid[..., 0]+t.x, grid[..., 1]+t.y
        grid[..., 0] -= dx
        grid[..., 1] -= dy + (chin-dy)*unit((y-176)/71)
        other = warp(t.ims[donor], grid)
        valid = warp(t.masks[donor].astype(np.float32), grid)
        patch = t.work[i][r]
        # Blend only through the dark intrusion and its immediate rim.
        missing = (patch[..., 1] < 45) & (patch[..., 2] < 65)
        edge = cv.dilate(missing.astype(np.float32), disc(13))
        weight = blur(edge, 1.7) * blur(cv.dilate(valid, disc(9)), 1.25)
        weight *= unit((y-144-dy)/10)*unit((260-y)/11)*unit((405-x)/4)
        weight *= unit((x-338)/12)
        weight *= unit((394-x)/6 + unit((y-166-dy)/12)*3)
        if i >= 108:
            weight *= unit((224-y)/9)
        patch[:] = byte(patch + weight[..., None]*(other.astype(np.float32)-patch))
        t.masks[i][r] |= (weight > .45) & (valid > .5)


class Take:
    def __init__(self, s, path, pool):
        self.s, self.path = s, path
        self.out = OUT / path.stem
        self.ltx = comp.is_ltx(path)
        mask = comp.load_matte(path.with_name(path.stem + '_matte.npz'))
        self.n, self.h, self.w = mask.shape
        x, y, w, h = cv.boundingRect(mask.any(0).astype(np.uint8))
        self.x, self.y = max(0, x-28), max(0, y-28)
        self.roi = np.s_[self.y:y+h+28, self.x:x+w+28]
        self.sam = mask[:, *self.roi].astype(np.uint8)
        self.ims = []
        cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 3])
        for i in range(self.n):
            ok, im = cap.read()
            if not ok or im.shape[:2] != (self.h, self.w):
                raise ValueError(f'{path} does not match SAM frame {i}')
            self.ims.append(im[self.roi].copy())
        cap.release()
        self.frames = range(self.n)
        self.grid = np.indices(self.sam.shape[1:], dtype=np.float32)[::-1].transpose(1, 2, 0).copy()
        self.gray = [cv.cvtColor(im, cv.COLOR_BGR2GRAY) for im in self.ims]
        self.edit = {f: comp.take_index(s, path, f) for f in comp.window(s, path)
                     if not (s == '29' and self.ltx and f >= 20)}
        self.pool = pool

    def prepare(self):
        self.work = [im.copy() for im in self.ims]
        self.masks = list(self.pool.map(lambda i: anchor(self.s, self.work[i], self.sam[i],
                                                         self.x, self.y), self.frames))
        if self.s == '47':
            uncover_47(self)
        if self.s == '8':
            uncover_8(self)
        if self.s == '29' and self.ltx:
            # In profile SAM sometimes follows a fold into the satin lapel.
            # Find the first dark pixel after the striped marquee, then
            # continue the fabric through the entire width of the collar.
            for i in range(12, 46):
                r = np.s_[350-self.y:373-self.y, 371-self.x:425-self.x]
                red = self.ims[i][r][..., 2]
                left = np.argmax(red[:, :20] < 49, axis=1)
                left[~(red[:, :20] < 49).any(1)] = 10
                self.masks[i][r] |= np.arange(red.shape[1]) >= ndi.median_filter(left, 3)[:, None]
                self.masks[i][373-self.y:393-self.y, 381-self.x:425-self.x] = 1
            # One later, unused frame loses the top of the blurred glasses.
            cv.fillPoly(self.masks[49], [np.int32([(524, 400), (537, 392), (597, 390),
                                                   (623, 405), (630, 428), (624, 442),
                                                   (610, 426), (551, 410), (531, 412)])
                                          - [self.x, self.y]], 1)
        if self.s == '36':
            # Only the fingertips are visible on the left of the microphone
            # stand. The stand itself belongs to the plate, even inside her grip.
            tips = [(586,324,330), (583,324,333), (580,325,335),
                    (579,326,337), (579,325,336), (580,325,335),
                    (582,324,334), (585,322,334), (587,321,333)]
            for i, (x, y, bottom) in enumerate(tips, 80):
                poly = [(x,y), (591,y+1), (592,bottom+1), (x+3,bottom), (x,y+5)]
                cv.fillPoly(self.masks[i], [np.int32(poly)-[self.x,self.y]], 1)
        self.room = None
        if self.s != '12' and not (self.s == '29' and self.ltx):
            self.room = background(self.ims, self.masks)
        # Follow the repaired sleeves and cheek, not the motion of the
        # occluder. Evaluation still uses untouched source intensities.
        self.guide = ([cv.cvtColor(im, cv.COLOR_BGR2GRAY) for im in self.work]
                      if self.s in ('8', '47') else self.gray)

    def estimate(self, i):
        return solve(self.s, self.work[i], self.masks[i], self.room, self.x, self.y)

    def plate(self, f):
        plate = comp.plate_frame(self.s, f)
        return (plate[8:712] if self.ltx else plate)[self.roi]

    def old(self, i):
        if self.ltx and self.sam[i, -1].any():
            m = close(self.sam[i], 11, 1500)
            padded = cv.copyMakeBorder(m, 0, 8, 0, 0, cv.BORDER_CONSTANT)
            return blur(cv.erode(padded*255, np.ones((3, 3), np.uint8)), 1.5)[:-8]
        return baseline(self.s, self.sam[i], self.ims[i])

    def flow(self, pair):
        dis = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
        dis.setFinestScale(1)
        dis.setPatchStride(3)
        dis.setVariationalRefinementIterations(3)
        i, j = pair
        return dis.calc(self.guide[i], self.guide[j], None)

    def stabilize(self, i):
        # Follow the edge independently backwards and forwards. Weight down a
        # path when brightness or matte disagrees (occlusion, fast fingers).
        a = self.spatial[i][0]
        total, weights = a.copy(), np.ones_like(a)
        current = self.guide[i].astype(np.float32)
        for direction in (-1, 1):
            j = i
            coords = self.grid
            for w in (.95, .72, .46):
                k = j + direction
                if k not in self.spatial:
                    break
                flow = self.flows[j, k]
                coords = coords + (flow if i == j else warp(flow, coords))
                aligned = warp(self.spatial[k][0], coords)
                delta = current - warp(self.guide[k], coords)
                weight = w / (1 + (delta/23)**2 + ((a-aligned)/.50)**4)
                total += weight * aligned
                weights += weight
                j = k
        alpha = total / weights
        # Zero residual wisps outside the support. Keep fully covered interiors exact.
        alpha = unit((alpha-.012)/.976)
        alpha[a == 0] = 0
        alpha[a == 1] = 1
        return alpha

    def filenames(self, i):
        return [self.out / f'{prefix}_{i:04d}.png' for prefix in ('a', 'fg')]

    def save(self, i):
        a = self.stabilize(i)
        fg = straight(self.work[i], a, self.spatial[i][1])
        if self.s == '7':
            y, x = np.ogrid[self.y:self.y+a.shape[0], self.x:self.x+a.shape[1]]
            sleeve = unit((x-917)/8)*unit((y-228)/7)*unit((298-y)/10)
            w = sleeve * unit((1-a)*2.4)
            cloth = self.work[i][:, 908-self.x:916-self.x].mean(1)
            fg = byte(fg + w[..., None]*(cloth[:, None]-fg))
        if self.s == '50':
            y, x = np.ogrid[self.y:self.y+a.shape[0], self.x:self.x+a.shape[1]]
            # For fractional skin, reduce residual poster colours. Match the
            # chroma of adjacent unoccluded fingers even across a printed line.
            w = unit((x-621)/17)*unit((y-358)/20)*unit((624-y)/12)*unit((.96-a)*1.8)
            fg = byte(fg + w[..., None] * (np.array([82, 123, 205], np.float32)-fg)*.78)
        if self.s == '36':
            # Unmix the haze through which the left trouser leg vanishes.
            y = np.arange(self.y, self.y+len(a))[:, None]
            dark = unit((y-533)/45) * unit((1-a)*1.35)
            cloth = self.work[i][510-self.y:520-self.y, 671-self.x:681-self.x].mean((0, 1))
            fg = byte(fg*(1-dark[..., None]) + cloth * dark[..., None])
            if i >= 80:
                # The final tiny highlights take on the curtain's red. Use
                # the chroma of the same hand in open light, keeping detail.
                tips = fg[310-self.y:345-self.y, :594-self.x]
                ref = np.float32([182, 208, 239])
                c = tips.astype(np.float32)
                skin = ref + .87*(c[..., 1:2]-146)
                tips[:] = byte(.63*skin + .37*c)
        if self.s == '8':
            y, x = np.ogrid[self.y:self.y+a.shape[0], self.x:self.x+a.shape[1]]
            cuff = (y > 350) & (y < 500) & ((x < 388) | (x > 530))
            spill = unit((37.-fg[..., 1])/23) * cuff * (1-a)
            fg[..., 2] = byte(fg[..., 2] * (1-spill))
        # The palette excludes green. Bound codec speckle and any hue overshoot.
        fg[..., 1] = np.minimum(fg[..., 1], np.maximum(fg[..., 0], fg[..., 2]))
        mask = byte(a*255)
        fg[mask == 0] = 0
        for path, data in zip(self.filenames(i), (mask, fg)):
            if path.exists():
                continue
            full = np.zeros((self.h, self.w, *data.shape[2:]), np.uint8)
            full[self.roi] = data
            tmp = path.with_suffix('.tmp.png')
            if not cv.imwrite(str(tmp), full, [cv.IMWRITE_PNG_COMPRESSION, 2]):
                raise OSError(tmp)
            tmp.replace(path)

    def generate(self):
        self.out.mkdir(parents=True, exist_ok=True)
        todo = [i for i in self.frames if not all(p.exists() for p in self.filenames(i))]
        if not todo:
            return 0
        self.prepare()
        context = sorted({j for i in todo for j in range(max(0, i-3), min(self.n, i+4))})
        self.spatial = dict(zip(context, self.pool.map(self.estimate, context)))
        pairs = [(i, i+d) for i in context for d in (-1, 1) if i+d in self.spatial]
        self.flows = dict(zip(pairs, self.pool.map(self.flow, pairs)))
        list(self.pool.map(self.save, todo))
        del self.flows, self.spatial, self.work, self.room, self.masks, self.guide
        return len(todo)


def warp(array, coords):
    return cv.remap(array, coords, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)


def load_pair(t, i):
    a, fg = [cv.imread(str(p), cv.IMREAD_UNCHANGED) for p in t.filenames(i)]
    if (a.shape != (t.h, t.w) or fg.shape != (t.h, t.w, 3) or a.dtype != np.uint8
            or fg.dtype != np.uint8 or not a.max()):
        raise ValueError(f'Invalid output {t.path.stem} frame {i}')
    return a[t.roi].copy(), fg[t.roi].copy()


def flicker(t, i, masks):
    # Independent evaluation flow, not DIS. Fixed band for all three candidates.
    flow = cv.calcOpticalFlowFarneback(t.gray[i], t.gray[i-1], None, .5, 4, 19, 4, 5, 1.1, 0)
    band = cv.morphologyEx(t.sam[i], cv.MORPH_GRADIENT, disc(13))
    aligned = warp(masks[i-1], t.grid+flow)
    return [band.sum(), *cv.sumElems(cv.absdiff(aligned, masks[i])*band[..., None])[:3]]


def composite(plate, a, fg):
    return plate.astype(np.float32) + (a.astype(np.float32)/255)[..., None]*(fg.astype(np.float32)-plate)


def sample(arr, coords):
    return warp(arr, coords[None].astype(np.float32))[0].astype(np.float32)


def contamination(t, f, masks):
    """Estimate source-room contribution remaining on the new plate.

    Use held-out transects across the old contour, without the matting model's
    F, B, confidence or temporal room. Reject multicolour / ambiguous transects.
    """
    i = t.edit[f]
    plate = t.plate(f)
    im = t.ims[i]
    new, fg = load_pair(t, i)
    old = masks[i][..., 1]
    mask = close(t.sam[i], 11, 1500)
    edge = mask - cv.erode(mask, disc(3))
    soft = blur(mask.astype(np.float32), 2.4)
    y, x = np.nonzero(edge)
    pos = t.grid[y, x]
    n = np.column_stack([cv.Sobel(soft, cv.CV_32F, dx, 1-dx)[y, x] for dx in (1, 0)])
    n /= np.sqrt(dot(n, n)[:, None]+1e-6)
    pos -= .5*n
    front, back = sample(im, pos+6*n), sample(im, pos-6*n)
    df, db = front-sample(im, pos+8*n), back-sample(im, pos-8*n)
    span = back-front
    denom = dot(span, span)
    use = (denom >= 60**2) & (dot(df, df) <= 26**2) & (dot(db, db) <= 26**2)
    use &= (sample(mask*255, pos+6*n) > 240) & (sample(mask*255, pos-6*n) < 15)
    coords = np.rint(pos[use, None]+n[use, None]*np.arange(-4, 5)[None, :, None]).astype(int)
    xx, yy = coords.reshape(-1, 2).T
    yy = yy.clip(0, len(im)-1)
    front = np.repeat(front[use], 9, axis=0)
    span = np.repeat(span[use], 9, axis=0)
    denom = np.repeat(denom[use], 9)
    c, p = im[yy, xx].astype(np.float32), plate[yy, xx].astype(np.float32)
    frac = unit(dot(c-front, span)/denom)
    err = c-front-frac[:, None]*span
    ok = dot(err, err) < 26**2
    # Also report 8 away from the cuff repairs. At the former cut through
    # the sleeve the old two-colour model doesn't account for black satin.
    selections = [ok]
    if t.s == '8':
        cuffs = (yy+t.y >= 340) & (yy+t.y < 510) & ((xx+t.x < 390) | (xx+t.x >= 510))
        selections.append(ok & ~cuffs)
    covered = [sel & (frac < .1) for sel in selections]
    result = [[sel.sum(), inside.sum()] for sel, inside in zip(selections, covered)]
    for alpha, color in ((old, im), (new, fg)):
        a = alpha[yy, xx].astype(np.float32)/255
        test = composite(p, alpha[yy, xx], color[yy, xx])
        ideal = p + a[:, None]*(front-p)
        spill = np.clip(dot(test-ideal, span)/denom, 0, a)
        visibility = np.abs(front+span-p).mean(1)
        for row, sel, inside in zip(result, selections, covered):
            row.extend([spill[sel].sum(), (spill*visibility)[sel].sum(), a[inside].sum()])
    return np.ravel(result)


def measure(t):
    masks = list(t.pool.map(lambda i: cv.merge([255*t.sam[i], t.old(i),
                                              cv.imread(str(t.filenames(i)[0]), 0)[t.roi]]), t.frames))
    # Follow consecutive native frames through the last one used, including
    # LongCat frames between adjacent samples of the 24 fps edit.
    lo, hi = min(t.edit.values()), max(t.edit.values())
    flick = np.sum(list(t.pool.map(lambda i: flicker(t, i, masks), range(lo+1, hi+1))), axis=0)
    spill = np.sum(list(t.pool.map(lambda f: contamination(t, f, masks), t.edit)), axis=0)
    return np.concatenate([flick, spill[:8]]), spill[8:]


def metrics(stats):
    return dict(flicker_pct=dict(zip(('sam', 'edit', 'new'), 100*stats[1:4]/stats[0]/255)),
                source_pct=dict(edit=100*stats[6]/stats[4], new=100*stats[9]/stats[4]),
                spill_levels=dict(edit=stats[7]/stats[4], new=stats[10]/stats[4]),
                coverage_pct=dict(edit=100*stats[8]/stats[5], new=100*stats[11]/stats[5]),
                band_samples=int(stats[0]), spill_samples=int(stats[4]))


# Shot frames (1-based), crop centres and widths in take space. Each row
# contains two matched comparisons. Titles live in the margins only.
CROPS = {
    '7': [(12, (882, 213, 132), (858, 290, 131)),
          (37, (875, 220, 160), (893, 365, 147)),
          (73, (884, 210, 131), (906, 285, 127))],
    '8': [(7, (469, 159, 233), (476, 403, 380)),
          (60, (469, 159, 233), (580, 488, 211)),
          (119, (464, 171, 247), (568, 408, 215))],
    '47': [(6, (420, 184, 270), (394, 460, 224)),
           (44, (428, 187, 280), (347, 328, 178)),
           (87, (433, 181, 270), (515, 507, 228))],
    '50': [(7, (503, 329, 218), (618, 553, 158)),
           (36, (482, 348, 267), (636, 541, 151)),
           (71, (501, 326, 213), (629, 448, 170))],
    '4': [(1, (906, 244, 295), (1040, 631, 178)),
          (56, (900, 239, 294), (776, 493, 249))],
    '12': [(12, (545, 144, 172), (555, 311, 209)),
           (60, (546, 160, 184), (633, 268, 141)),
           (92, (720, 183, 181), (616, 356, 150))],
    '15': [(12, (623, 303, 387), (865, 546, 285)),
           (68, (598, 305, 395), (429, 557, 278))],
    '23': [(4, (395, 164, 250), (396, 321, 279)),
           (33, (399, 163, 255), (459, 382, 207))],
    '29_open': [(9, (438, 297, 231), (578, 479, 205)),
                (18, (424, 283, 219), (523, 337, 204))],
    '29': [(49, (417, 301, 239), (495, 543, 184))],
    '36': [(12, (692, 295, 159), (624, 319, 125)),
           (44, (690, 297, 155), (696, 569, 169)),
           (84, (693, 294, 165), (612, 352, 132))],
}


def comparison_rows(t):
    key = '29_open' if t.s == '29' and t.ltx else t.s
    rows = []
    for f, *crops in CROPS[key]:
        i = t.edit[f]
        a, fg = load_pair(t, i)
        base = comp.plate_frame(t.s, f)
        old, new = base.copy(), base.copy()
        for dst, op, rgb in [(old, t.old(i), t.ims[i]), (new, a, fg)]:
            canvas = dst[8:712] if t.ltx else dst
            af = op.astype(np.float32)[..., None]/255
            canvas[t.roi] = (canvas[t.roi]*(1-af) + rgb*af).astype(np.uint8)
        kind = 'LTX' if t.ltx else 'LongCat'
        row = np.full((552, 2058, 3), (22, 21, 23), np.uint8)
        for j, (cx, cy, side) in enumerate(crops):
            x = int(np.clip(cx-side//2, 0, t.w-side))
            y = int(np.clip(cy-side//2, 0, t.h-side)) + 8*t.ltx
            for k, (src, label) in enumerate([(old, 'SAM / edit'), (new, 'Refined')]):
                left = 1036*j + k*511
                row[37:547, left:left+510] = cv.resize(src[y:y+side, x:x+side], (510, 510),
                                                        interpolation=cv.INTER_CUBIC)
                txt = f'{t.s}   F{f:03d}   {kind}    /    {label}    {510/side:.1f}x'
                cv.putText(row, txt, (left+12, 25), cv.FONT_HERSHEY_SIMPLEX, .59,
                           (211, 231, 249) if k else (182, 181, 187), 1, cv.LINE_AA)
        rows.append(row)
    return rows


def write_json(path, obj):
    tmp = path.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(obj, indent=2) + '\n')
    tmp.replace(path)


def process(s, path, pool):
    start = time.perf_counter()
    t = Take(s, path, pool)
    count = t.generate()
    middle = time.perf_counter()
    print(f'{path.stem}  {count}/{t.n} written  {middle-start:.2f}s', flush=True)
    stats, extra = measure(t)
    rows = comparison_rows(t)
    end = time.perf_counter()
    record = t.out / 'meta.json'
    timing = {'build_s': round(middle-start, 3), 'measure_and_crops_s': round(end-middle, 3),
              'frames_written': count, 'process_high_water_MiB': round(resource.getrusage(
                  resource.RUSAGE_SELF).ru_maxrss/1024, 1)}
    if count == 0 and record.exists():
        timing = json.loads(record.read_text())['timing']
    method = ('SAM trimap, shot-specific ownership fixes, two-scale local colour lines, '
              'bidirectional seven-frame DIS consensus and regularized straight-colour recovery')
    if s != '12' and not (s == '29' and t.ltx):
        method += ', robust temporal background from uncovered pixels'
    if s == '8':
        method += ', curtain occlusions on cuffs filled from aligned take frames 184 and 23 (zero-based)'
    if s == '47':
        method += ', cheek and shoulder occlusions filled from aligned take frames 21, 106 and 22 (zero-based)'
    meta = dict(shot=s, take=str(path.relative_to(ROOT)), width=t.w, height=t.h,
                frames=t.n, fps=24 if t.ltx else 25, y=8 if t.ltx else 0,
                first_index=0, alpha='a_%04d.png gray uint8', foreground='fg_%04d.png straight BGR uint8 (OpenCV)',
                method=method, evaluated_take_indices=[min(t.edit.values()), max(t.edit.values())],
                metrics=metrics(stats), timing=timing)
    if extra.size:
        detail = metrics(np.concatenate([stats[:4], extra]))
        meta['outside_cuffs'] = {k: detail[k] for k in ('source_pct', 'spill_levels', 'spill_samples')}
        print('8 outside cuffs', json.dumps(meta['outside_cuffs']), flush=True)
    write_json(record, meta)
    print(f'{path.stem}  evaluation {end-middle:.2f}s  {json.dumps(meta["metrics"])}', flush=True)
    return stats, rows


def complete(s):
    if not (REVIEW / f'mattes_{s}.jpg').exists():
        return False
    for path in picks(s):
        folder = OUT / path.stem
        record = folder / 'meta.json'
        if not record.exists():
            return False
        n = json.loads(record.read_text())['frames']
        if not all((folder / f'{p}_{i:04d}.png').exists() for i in range(n) for p in ('a', 'fg')):
            return False
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('shots', nargs='*', default=SHOTS)
    ap.add_argument('--review', action='store_true', help='Repeat measurement and sheets for completed takes')
    args = ap.parse_args()
    with ThreadPoolExecutor(7) as pool:
        for s in args.shots:
            if s not in SHOTS:
                ap.error(f'Expected a picked shot from {SHOTS}')
            if not args.review and complete(s):
                print(f'{s}  already complete', flush=True)
                continue
            rows, totals = [], np.zeros(12)
            for path in picks(s):
                stats, images = process(s, path, pool)
                rows.extend(images)
                totals += stats
            dest = REVIEW / f'mattes_{s}.jpg'
            if not cv.imwrite(str(dest), np.vstack(rows), [cv.IMWRITE_JPEG_QUALITY, 97]):
                raise OSError(dest)
            if s == '29':
                print('29 combined', json.dumps(metrics(totals)), flush=True)


if __name__ == '__main__':
    main()
