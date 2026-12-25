"""Refine picked M4 SAM tracks into straight foreground and opacity, then compare on the edit plates.

timeout 1800 scripts/capped.sh 18 .venv/bin/python -I scripts/codex_matte.py 47 8 51 4 7 12 15 23 36
"""
import sys
sys.dont_write_bytecode = True
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'

import argparse
import hashlib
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
SHOTS = '47 8 51 4 7 12 15 23 36'.split()
UNCHANGED = ('29', '50')  # Available by explicit request only.
# The wide redraws reuse some stems. Bind every authored correction and
# crop to the video itself. A numeric key is an original (narrow) profile.
PROFILES = {
    'cf57a6c133eb8cbee935': '47w', 'b0e12ebe9b5b91c468b1': '8w',
    'bcabecb05d135aaebc97': '51w', '964dafff0635b63aa01d': '4w',
    'f158f2e074dc0c425c92': '51w_s102',
    'd3e768733ba98a7753a1': '7w', '4a42780aa267c2f980b9': '12w',
    'ea9935f9ec3e86f15ece': '15w', 'e5c23e8b4e1004cef9e5': '23w',
    'c790caefee7cd5602a1d': '36w',
    '82abd0bb5dc1ffb24814': '29', '17c9332f8fb289b10fbb': '29',
    '9152c7f31f8294939f88': '50',
    '2f5c39235b614f63bfc6': '47', '52d423967d07bd7afaef': '8',
    'ab018bf2a866808a8f5f': '4', '82caf394a9251801afe7': '7',
    '08a0fd8c2e28d9c2f408': '12', 'bc746e107fac5f68a1ee': '15',
    'ed530c87854740717238': '23', 'ed70f67e3e501b856267': '36',
}


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def anchor(s, im, m, x0, y0, i):
    """Repair ownership before building the narrow trimap. Coordinates are in the raw take."""
    y, x = np.ogrid[y0:y0+m.shape[0], x0:x0+m.shape[1]]
    if s.endswith('w'):
        return wide_anchor(s, im, m, x0, y0, i)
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


NOTES = {
    '47w': 'seal card seams, interpolate collar against player and dark trouser edge',
    '8w': 'follow fingers and shadowed sleeve buttons against curtain, keep both arm gaps open',
    '51w': 'isolate gold links over black, track dial, interpolate across bow on free hand (35-105)',
    '51w_s102': ('fit watch case and key hanging links over black, follow dark trouser seams, '
                 'recover free fingers across bow (105-114), exclude player behind curls (110-128)'),
    '4w': 'trace hands at bottom crop and reject black player beside sleeve',
    '7w': 'recover hand over music stand (10-19), unmix sleeve by luminance and continue dark leg across player',
    '12w': 'local trimap for moving limbs, curtain gaps and shoe tips at 69-77 and 103-107',
    '15w': 'local and temporal hair and shoulder edges',
    '23w': 'seal envelope seams and interpolate dark leg where it merges with player',
    '36w': 'recover fingertips over microphone, span wrist dropout at 15-69 using skin from 68',
}


def wide_anchor(s, im, sam, x0, y0, i):
    """Corrections for the wide takes only, in native take coordinates."""
    m = close(sam, 3, 50)
    y, x = np.ogrid[y0:y0+m.shape[0], x0:x0+m.shape[1]]
    g, red = im[..., 1], im[..., 2]
    if s == '47w':
        # Both forearms are in front of the jacket. Fill prop seams inside
        # their span without widening or trimming the outside of either elbow.
        solid = close(m, 7, 4200)
        zone = (y >= 166) & (y <= 392)
        m = np.where(zone, solid, m)
        m[(y >= 231) & (y < 352) & (x >= 370) & (x <= 518)] = 1
        # The bow and the black collar merge on screen left for a short time.
        if 35 <= i <= 82:
            height = np.argmax(g[191-y0:222-y0, 394-x0] > 72)+191
            edge = 396 + .60*(203-y)
            collar = (y >= 181) & (y < height) & (x <= 411) & (x >= 379)
            m[collar] = (x >= edge)[collar]
        # Below the hem SAM wanders along black-on-black. Carry the smooth
        # taper from the visible hem to the lower crop, preserving its sway.
        r = np.median(last(m)[567-y0:580-y0])+x0
        right = np.interp(y, [564, 590, 660, 720], [r+1, r-1, 508, 505])
        left = np.interp(y, [665, 700, 720], [371, 373, 374])
        m[(y >= 564) & (x >= 455)] = (x <= right)[(y >= 564) & (x >= 455)]
        m[(y >= 670) & (x < 455)] = (x >= left)[(y >= 670) & (x < 455)]
    if s == '8w':
        # Unlike the old take, both sleeves and wrists are present.
        # Skin, ivory fabric and dark buttons all differ from saturated red.
        near = cv.dilate(m, disc(23)) > 0
        zone = near & (y >= 346) & (y < 530) & (x >= 492)
        m[zone & ((g > 31) | (red < 39))] = 1
        m = close(m, 3, 70)
    if s == '51w':
        # Small isolated prop detections appear beside the real links.
        # Their entire hanging region is estimated explicitly below.
        hand = (y > 225) & (y < 318) & (x > 542)
        m[hand & (g > 74) & (cv.dilate(m, disc(11)) > 0)] = 1
        m = close(m, 3, 90)
        m[(x > 554) & (y > 326) & (y < 518) & (g < 40)] = 0
        # Keep the second hand, including its separate fingertips.
        skin = (y >= 537) & (y < 670) & (x >= 516) & (x < 586)
        m[skin & (g > 70) & (red > 115)] = 1
        if 35 <= i <= 105:
            bridge_bow(im, m, x0, y0)
        # The left trouser leg merges into the black player for most of
        # its height. Derive the fall of the cloth from the last lit rows.
        hip = np.median(np.argmax(m[550-y0:560-y0], axis=1))+x0
        zone = (x < 402) & (y >= 560)
        m[zone] = (x >= hip-.068*(y-555))[zone]
        # Reject the isolated prop dots on the black suit. Only the dial,
        # chain and hand are allowed to break away from the main component.
        _, labels, stats, _ = cv.connectedComponentsWithStats(m)
        m[stats[labels, cv.CC_STAT_AREA] < 120] = 0
    if s == '4w':
        # Solid satin and trousers up to the inner side of the hanging
        # hand. A black stand-in from the room reaches the opposite side.
        lit = (g > 42) & (x > 885) & (x < 1037) & (m > 0)
        right = ndi.median_filter(last(lit), 3)[:, None]+x0
        hem = (y >= 632) & (x > 900)
        m[hem] = (x <= right)[hem]
        m[(y >= 598) & (x >= 802) & (x <= 934)] = 1
        fingers = (x < 800) & (y > 640)
        m[fingers & (g > 91) & (red > 154)] = 1
        curtain = (x >= 774) & (red > 115) & (red > 2.27*g) & (g < 85)
        m[fingers & curtain] = 0
        m[fingers & (g < 22) & (red < 55) & (x < 783)] = 0
    if s == '7w':
        # In the take the bassist touches the trousers immediately under the
        # hand. Follow the straight seam down to the part clear of the bass.
        right = np.interp(y, [323, 338, 385], [928, 929, 931])
        zone = (y > 323) & (y < 385) & (x > 917)
        m[zone] = (x <= right)[zone]
        # The glint on the cable is fixed to the floor, past the shoe.
        m[(y >= 485) | ((y >= 478) & (x > 912))] = 0
        if 13 <= i <= 19:
            hand = (x < 845) & (y > 166) & (y < 246)
            m[hand & (g > 120) & (red > 210)] = 1
            m[hand & (x <= 823)] = 0
    if s == '23w':
        solid = close(m, 7, 3200)
        m = np.where((y >= 225) & (y < 391), solid, m)
        m[(x > 299) & (x < 470) & (y >= 246) & (y < 385)] = 1
        # The leg edge disappears into a moving black silhouette.
        zone = (x > 425) & (y > 560)
        m[zone] = (x <= np.interp(y, [560, 605, 720], [479, 477, 480]))[zone]
    if s == '12w':
        # Keep the slits of curtain clear when the elbows come in.
        sleeve = (y > 218) & (y < 357) & (x < 752)
        m[sleeve & (g < 39) & (red > 81) & (red > 3.6*g)] = 0
        # A fast black toe separates from the bare ankle as it swings
        # across the board and again over a brass ring. Stay inside the
        # measured sweep. Only include the dark shoe, not the floor.
        shoe = {
            69: (672, 440, 706, 454), 70: (680, 446, 720, 461),
            71: (698, 449, 746, 467), 72: (713, 455, 757, 471),
            73: (727, 459, 771, 475), 74: (746, 469, 796, 487),
            75: (765, 480, 807, 505), 76: (774, 493, 814, 522),
            77: (776, 513, 813, 546),
            103: (641, 533, 665, 559), 107: (687, 613, 711, 629),
        }
        if i in shoe:
            l, top, end, btm = shoe[i]
            toe = ((x-(l+end)/2)/((end-l)/2))**2 + ((y-(top+btm)/2)/((btm-top)/2))**2
            m[(toe < 1) & (red < 32) & (cv.dilate(m, disc(41)) > 0)] = 1
            m = close(m, 5, 50)
        # In the three lowest-contrast frames the dark sole and its
        # shadow are contiguous. Use the ankle and toe marks instead.
        outlines = {
            104: [(640,538), (652,546), (668,551), (675,564), (676,573),
                  (666,569), (651,557), (640,546)],
            105: [(646,555), (663,563), (677,573), (684,583), (680,590),
                  (666,584), (655,574)],
            106: [(656,572), (679,579), (691,596), (704,605), (702,612),
                  (685,612), (672,599)],
        }
        if i in outlines:
            cv.fillPoly(m, [np.int32(outlines[i])-[x0,y0]], 1)
    if s == '36w':
        # Do not promote a narrow strip of the microphone or its cable
        # between the palm and the stand. The raised hand is solved below.
        if i <= 16 or 66 <= i <= 69:
            # A vertical line on the original stand crosses the palm,
            # then turns into a light glint across the black cuff. Require
            # matching skin or satin on both sides of the narrow streak.
            patch = im[292-y0:355-y0, 601-x0:629-x0]
            yy, xx = np.ogrid[292:355, 601:629]
            if i <= 10:
                clean = cv.morphologyEx(patch, cv.MORPH_CLOSE, np.ones((1, 5), np.uint8))
                use = (xx >= 607) & (xx <= 612) & (yy >= 310)
                use &= (clean[..., 1] > 109) & (clean[..., 2] > 134)
            else:
                clean = cv.morphologyEx(patch, cv.MORPH_OPEN, np.ones((1, 7), np.uint8))
                use = (xx >= 612) & (xx <= 620) & (clean[..., 1] < 44) & (patch[..., 1] < 113)
            patch[use] = clean[use]
        m[(x <= 604) & (y <= 368)] = 0
        if 15 <= i <= 69:
            m[(x < 621) & (y < 311)] = 0
        arm = (x > 606) & (x < 635) & (y < 312) & (y >= 281)
        m[arm & (g < 49) & (red < 70)] = 1
        if 15 <= i <= 69:
            m[(x <= 616) & (y <= 309) & (y >= 269) & (g > 63)] = 0
    if m[-8].any():
        m[-4:] = m[-5]
    return m


def stand_crossing(t, i, a):
    """Recover the very blurred hand crossing the black music stand in 7."""
    if not 10 <= i <= 19:
        return
    # Measured wrist positions and vertical motion envelope of the sweep.
    top, bottom, end = [
        (252,282,835), (243,274,831), (232,263,829), (220,249,826),
        (209,236,829), (202,229,832), (194,219,836), (191,215,839),
        (179,204,844), (175,203,846)][i-10]
    r = np.s_[top-t.y:bottom-t.y, 794-t.x:end-t.x]
    c = t.ims[i][r].astype(np.float32)
    bg = t.ims[6][r].astype(np.float32)
    _, g, red = cv.split(c)
    # Recover the translucent pink blur on black and the much less
    # contrasted movement on red separately. Exclude the fixed stand.
    light = unit((red-bg[..., 2]-10)/195) * unit((red-g-19)/46)
    skin = unit((g-79)/69)*unit((red-175)/42)
    key = blur(np.maximum(light, skin), .78)
    yy, xx = np.indices(key.shape)
    w = unit(np.minimum(yy, len(key)-yy)/3)*unit((end-794-xx)/3)
    if 14 <= i <= 17:
        # The pale wrist is still visible to the right of the stand. The
        # green channel separates it from the similarly bright red curtain.
        gain = g-bg[..., 1]
        wrist = unit((g-87)/48)*unit((red-140)/59)*unit((gain+3)/20)
        wrist *= unit((xx+794-817)/4)
        key = np.maximum(key, blur(wrist, .91))
    # On the rise, the hand sweeps up out of the stand. Keep the black
    # cuff and reject glints from the stationary microphone to its left.
    if i >= 15:
        start, seam = [(819, 224), (821, 217), (828, 209),
                       (830, 201), (831, 198)][i-15]
        w *= unit((xx+794-start)/3)*unit((seam-yy-top)/4)
        key = np.maximum(key, a[r]*.92)
    elif i < 13:
        key = np.maximum(key, a[r]*.80)
    else:
        key = np.maximum(key, a[r]*.88*unit((xx+794-817)/4))
        # Motion trails over the stand are much darker than on the red.
        key = np.maximum(key, blur(light, 2.05)*.88)
    a[r] += w*(key-a[r])
    mix = w*unit((1-key)*1.9)
    if 14 <= i <= 17:
        # Keep opaque satin where the recovered wrist meets the cuff.
        start = [824, 825, 827, 831][i-14]
        satin = unit((xx+794-start)/2)*unit((128-red)/56)
        bridge = cv.morphologyEx(a, cv.MORPH_CLOSE, np.ones((1, 9), np.uint8))[r]
        a[r] += satin*(bridge-a[r])
        mix *= 1-satin
    t.work[i][r] = byte(c + mix[..., None]*(np.float32([133,157,242])-c))


def microphone_hand(t, i):
    """Use the exposed curtain as a reference above the right mic bracket.
    The grip stays behind the yoke. There are only a few visible skin pixels
    between its outer edge and the band, sometimes completely erased.
    """
    r = np.s_[241-t.y:311-t.y, 603-t.x:641-t.x]
    im = t.work[i][r]
    c = im.astype(np.float32)
    y, x = np.mgrid[241:311, 603:641].astype(np.float32)
    bg = t.ims[81][r].astype(np.float32)
    # Highlights on the nails and the darker, rolled-under fingertips
    # both move in front of red. Keep the original microphone out.
    diff = np.maximum(c[..., 1]-bg[..., 1], (bg[..., 2]-c[..., 2])*.72)
    tips = (y <= 270) & (x >= 609) & (x < 635)
    key = unit((diff-14)/32) * tips
    key *= unit((c[..., 2]-c[..., 1]-13)/21)
    bright = (c[..., 1] > 150) & tips
    key *= cv.dilate(bright.astype(np.float32), disc(17))
    key = blur(cv.morphologyEx(key, cv.MORPH_CLOSE, disc(3)), .68)
    m = t.masks[i][r]
    m[tips] = key[tips] > .38
    if 15 <= i <= 69:
        # Track the cuff's top and use an exposed strip from take frame 68
        # on the narrow, right side of the yoke. Leave intact skin alone.
        cuff = 280+np.argmax((c[39:, 15:26, 1] < 53).sum(1)>2)
        side = np.interp(i, [15,17,20,25,30,60,64,66,67,69],
                         [627,626,623,622,621,621,622,624,628,629])
        v = unit((y-270)/(cuff-270))
        left = 617 - 1.6*unit((277-y)/7)
        right = side + (y-272)*.035 - .65*np.sin(v*np.pi)
        u = unit((x-left)/(right-left))
        src = np.stack((623+7*u-t.x, 284+10*v-t.y), axis=-1)
        wrist = warp(t.ims[68], src.astype(np.float32)).astype(np.float32)
        wrist *= (.71+.29*u)[..., None]
        use = (x > left) & (x <= right) & (y >= 270) & (y < cuff)
        if i in (15, 16, 68, 69):
            use &= (y >= 277) & (x >= 620)
        w = use * unit((171-c[..., 1])/32) * unit((c[..., 1]-50)/32)
        im[:] = byte(c+(w[..., None]*(wrist-c)))
        m[use] = 1
        # A three-pixel strip of wrist can have no interior in a standard
        # trimap. Keep a solid centre beside the mic and soften the joins.
        if 17 <= i <= 67:
            tips |= use
            key[use] = (unit((right+.7-x)/1.5)*unit((x-left)/1.4))[use]
            join = (x >= 613) & (x <= right+2) & (y >= 267) & (y <= 274)
            joined = cv.morphologyEx(key, cv.MORPH_CLOSE, disc(5))
            key[join] = blur(joined, .72)[join]
            tips |= join
    return r, tips, key


def bridge_bow(im, m, x0, y0):
    """The musician's bow cuts across about ten rows of the hanging hand.
    Interpolate between intact rows at equal distances from the skin edge.
    """
    src = im[603-y0:627-y0, 548-x0:595-x0]
    right = last(src[..., 1] > 99)
    top, bot = np.median(right[:3]), np.median(right[-3:])
    cols = np.arange(src.shape[1], dtype=np.float32)
    for k in range(3, 21):
        w = (k-2)/19
        edge = top + w*(bot-top) + 1.2*4*w*(1-w)
        if edge < 20:
            continue
        dx = cols-edge
        upper = sample(src, np.column_stack([dx+top, np.full_like(dx, 2)]))
        lower = sample(src, np.column_stack([dx+bot, np.full_like(dx, 21)]))
        mix = unit((cols-16)/4)*min(1, (k-2)/3, (21-k)/3)
        mix *= unit((6-dx)/3)
        line = src[k]
        line[:] = byte(line+mix[:, None]*((1-w)*upper+w*lower-line))
        m[603-y0+k, 548-x0:595-x0] |= (dx <= 0) & (cols >= 16)


def free_hand_s102(t, i):
    """Remove the take's bow only where it cuts through the swinging fingers.

    Work in rows parallel to the bow. On approach and departure there is
    skin on both sides, so follow the finger creases between those rows.
    At the apex the tips are hidden. Align the visible tips just below the
    bow in 107 to the moving knuckles and remaining ends of the fingers.
    """
    rect = np.s_[595-t.y:636-t.y, 559-t.x:615-t.x]
    y, x = np.mgrid[595:636, 559:615].astype(np.float32)
    v = y - (608 + .27*(x-569))
    im = t.work[i][rect]

    def fetch(frame, col, level):
        line = np.stack([col-t.x, 608 + .27*(col-569) + level-t.y], axis=-1)
        return warp(t.ims[frame], line.astype(np.float32)).astype(np.float32)

    if 108 <= i <= 111:
        dx, dy = {108: (7, 8), 109: (11, 14), 110: (11, 14), 111: (7, 12)}[i]
        tips = fetch(107, x-dx, np.maximum(10.7, v+dy))
        blend = unit((x-563)/4)*unit((v+5)/3)*unit((13-v)/3)
        # The high side of the sloping bow is already beyond the
        # fingertips. Keep it outside the restored silhouette.
        right = 593+dx-.82*(v+dy-10)
        blend *= unit((right+5-x)/3)
    else:
        # Horizontal shifts along the exposed finger edges from v=-4 to 13.
        dx = {105: 1, 106: -2, 107: -6, 112: -5, 113: -2, 114: 2}[i]
        f = unit((v+4)/17)
        above = fetch(i, x-dx*f, -4)
        below = fetch(i, x+dx*(1-f), 13)
        tips = above + f[..., None]*(below-above)
        blend = unit((x-563)/4)*unit((v+4)/2)*unit((13-v)/3)
    im[:] = byte(im + blend[..., None]*(tips-im))


def curl_s102(i, y):
    start = np.interp(i, [110, 114, 117, 121, 124, 128], [395, 392, 391, 392, 394, 393])
    return start + .022*np.maximum(y-197, 0)**2 + .005*np.maximum(188-y, 0)**2


def masks_s102(t):
    """Ownership for the corrected singing take, independent of 51w."""
    y, x = np.ogrid[t.y:t.y+t.sam.shape[1], t.x:t.x+t.sam.shape[2]]
    # Both trouser edges merge with players. Measure the left hip just
    # below the hem and follow the visible right seam near the bottom.
    hip = np.median(t.sam[:, 544-t.y:554-t.y].argmax(2), axis=1) + t.x
    hip = ndi.gaussian_filter1d(hip, 1.3)
    hem = np.array([np.median(last(m[675-t.y:710-t.y])) + t.x for m in t.sam])
    # The tracker follows the musician's leg instead during the arm swing.
    hem[105:116] = np.linspace(hem[104], hem[116], 13)[1:-1]
    hem = ndi.gaussian_filter1d(ndi.median_filter(hem, 7), 2)

    def mask(i):
        if 105 <= i <= 114:
            free_hand_s102(t, i)
        im = t.work[i]
        g, r = im[..., 1], im[..., 2]
        m = close(t.sam[i], 3, 75)
        hand = (y > 238) & (y < 335) & (x > 540) & (x < 651)
        m[hand & (g > 108) & (g > .47*r) & (cv.dilate(m, disc(9)) > 0)] = 1
        # Remove the old suspended prop from the trimap beyond the junction
        # with the hand. Otherwise two mattes leave a faint second rim.
        m[(x >= 565) & (y >= 335) & (y < 540) & ((y < 455) | (x >= 588) | (g < 38))] = 0
        # SAM frequently loses a small curl beside the cheek, particularly
        # alongside the moving mouth. Continue through dark auburn only as
        # far as the first clear curtain or black silhouette on each row.
        section = np.s_[150-t.y:212-t.y, 501-t.x:570-t.x]
        lock = m[section]
        red = r[section]
        offset = np.arange(lock.shape[1])[None, :] - last(lock)[:, None]
        edge = (offset > 0) & (offset <= 13)
        barrier = np.cumsum(edge & ((red > 164) | (red < 24)), axis=1)
        lock[edge & (barrier < 2) & (red < 144) & (red >= 32)] = 1
        # The player's shoulder briefly meets the ivory shoulder. Follow
        # the first lit jacket row up to the start of the satin collar.
        if 36 <= i <= 55:
            section = np.s_[229-t.y:262-t.y, 373-t.x:409-t.x]
            top = np.argmax(g[section] > 124, axis=0)
            m[section][np.arange(33)[:, None] < top] = 0
        if i >= 110:
            # A black silhouette rises behind the screen-left curl. It
            # takes over the tracked hair outline near the end of the take.
            section = (y >= 179) & (y < 216) & (x < 404)
            m[section & (x < curl_s102(i, y))] = 0

        left = (y >= 550) & (x < 402)
        m[left] = (x >= hip[i]-.068*(y-550))[left]
        # Keep the black cuff between jacket and bracelet. Below the
        # bracelet the fingers start close to the trousers then lift clear.
        seam = np.interp(i, [0, 9, 30, 52, 76, 91, 100, 105, 110, 114, 119, 125, 128],
                        [526, 529, 529, 534, 534, 538, 540, 538, 534, 533, 532, 524, 523])
        right = seam + (hem[i]-seam)*unit((y-626)/69)
        free = (y >= 534) & (y <= 660) & (x >= 512) & (x <= 615)
        free &= (y > 546) | (x < 582)
        skin = free & (g > 84) & (g > .45*r) & (r > 112)
        if 105 <= i <= 114:
            # In the palm's shadow the red channel is the last to fade
            # into the player. Keep this side up to the last lit finger,
            # without including the red curtain on the far side.
            end = last(skin)[:, None]+t.x
            inside = (r > 46) & (x > 532) & (x <= end)
            start = np.argmax(inside, axis=1)[:, None]+t.x
            skin |= skin.any(1)[:, None] & (x >= start) & (x <= end) & (y >= 554) & (y <= 616)
        else:
            # Exclude a small solitary highlight on the tip of the bow.
            skin &= x < 570
        m[skin] = 1
        lower = (x > 492) & (y >= 560)
        m[lower] = ((x <= right) | skin)[lower]
        m[-4:] = m[-5]
        m = close(m, 5, 90)
        # Keep the main subject. The fine pendant has its own support.
        _, labels = cv.connectedComponents(m)
        return (labels == labels[329-t.y, 431-t.x]).astype(np.uint8)

    return list(t.pool.map(mask, t.frames))


def pendant_s102(t, i):
    """Track the case, top loop and both thin sides of the chain in s102."""
    rect = np.s_[260-t.y:551-t.y, 560-t.x:661-t.x]
    im = t.ims[i][rect].astype(np.float32)
    b, g, r = cv.split(im)
    y, x = np.mgrid[260:551, 560:661].astype(np.float32)
    white = (g > 200) & (b > 144) & (y > 425) & (x >= 575)
    _, _, stats, centres = cv.connectedComponentsWithStats(white.astype(np.uint8))
    centre = centres[1+stats[1:, cv.CC_STAT_AREA].argmax()] + [560, 260]
    # Reflections sometimes join the face to the rim. Fit its actual
    # silhouette on radial scans, omitting the suspension ring at the top.
    angle = np.linspace(-1.19, np.pi+1.19, 84)
    rays = np.column_stack([np.cos(angle), np.sin(angle)])
    for _ in range(2):
        radii = np.arange(17, 30, .25)
        pts = (centre-[560, 260]) + rays[:, None, :]*radii[None, :, None]
        radial = warp(g, pts.astype(np.float32))
        edge = 17 + .25*(radial >= 64).sum(axis=1)
        keep = np.abs(edge-23.5) < 4
        fit = np.column_stack([rays, np.ones(len(rays))])
        dx, dy, radius = np.linalg.lstsq(fit[keep], edge[keep], rcond=None)[0]
        centre += [dx, dy]
    cx, cy = centre
    d = np.hypot(x-cx, y-cy)
    case = unit((np.clip(radius, 23, 24)+1.1-d)/2.2)

    # The lower palm is the last wide skin-coloured row before the short
    # loop. Keep a narrow search area beside the sleeve as the arm rises.
    palm = 260 + np.flatnonzero((g[:90, 8:88] > 65).sum(1) > 34)[-1]
    zone = (y >= palm+1) & (y <= cy-19) & (x >= 568) & ((y <= 455) | (x > cx-24))
    zone |= d < 27
    # Near-black behind the chain separates gold from red curtain and
    # keeps the small spaces between strands open. Back the light key with
    # local coverage so the darker metal between glints remains solid.
    bright = unit((g-8)/192)
    support = blur(unit((g-48)/96), .92)
    links = np.maximum(bright, unit((support-.085)/.64))
    links *= unit((g-.45*r+5)/16)
    links *= unit((cy-19-y)/4)
    metal = zone & ((g > 130) | (d < 24))
    _, groups = cv.connectedComponents(cv.dilate(metal.astype(np.uint8), disc(7)))
    keep = groups == groups[round(cy)-260, round(cx)-560]
    links[~keep | (x > 643)] = 0
    return rect, zone, np.maximum(links, case).astype(np.float32)


def chain_key(t, i):
    """A tracked dial, and a light key restricted to the suspended links.
    There is no five-pixel-wide solid sample inside a three-pixel chain.
    """
    x0, y0 = 552, 250
    rect = np.s_[y0-t.y:535-t.y, x0-t.x:665-t.x]
    im = t.ims[i][rect].astype(np.float32)
    g, r = im[..., 1], im[..., 2]
    # The watch face is the largest near-white object in this part of the take.
    _, _, stats, centres = cv.connectedComponentsWithStats((g[153:, 12:] > 212).astype(np.uint8))
    obj = 1 + stats[1:, cv.CC_STAT_AREA].argmax()
    cx, cy = centres[obj] + [12, 153]
    yy, xx = np.indices(g.shape, dtype=np.float32)
    palm = np.flatnonzero((g[:96, 16:96] > 65).sum(axis=1) > 34)[-1]
    d = np.hypot(xx-cx, yy-cy)
    zone = (xx >= 15) & (yy >= palm+2) & (yy <= cy+29)
    zone |= d < 28
    # Gold over the near-black band. Reject red curtain and codec noise.
    light = unit((g-9)/188) * unit((g-.38*r+7)/22)
    bright = cv.dilate(light, disc(3))
    core = blur((g > 92).astype(np.float32), .85)
    key = np.maximum(.91*light+.09*bright, unit((core-.10)/.67))
    key = np.maximum(key, unit((np.minimum(r, g*1.5)-12)/240))
    # A narrow wedge of curtain passes behind the rim on the swing.
    # Isolate the metal above the dial, then end the key at the round case.
    key *= unit((g-.47*r+4)/20)
    key *= np.maximum(unit((cy-yy-20)/4), unit((25.1-d)/1.3))
    key = np.maximum(key, unit((24.3-d)/1.8))
    # The red curtain can enter the search rectangle as the player moves.
    # A strand has a continuous path of highlights back to the watch.
    metal = (zone & ((g > 130) | (d < 24))).astype(np.uint8)
    _, groups = cv.connectedComponents(cv.dilate(metal, disc(7)))
    keep = groups == groups[round(cy), round(cx)]
    key[~keep] = 0
    key[(xx+x0 > 638) & (yy < cy-28)] = 0
    return rect, zone, key.astype(np.float32)


def recover_gold(t, i, a, fg):
    rect, zone, key = t.gold[i]
    # Limit blur from the flow interpolation at subpixel glints. The temporal
    # estimate can still damp small changes between neighbouring links.
    opacity = a[rect]
    opacity[zone] += .55*(key[zone]-opacity[zone])
    c = t.ims[i][rect].astype(np.float32)
    weight = opacity[..., None]
    # Unmix against the dark surround. Use neighbouring lit metal as the
    # prior for the very faint edge, preserving the dark marks on the dial.
    support = (opacity > .86).astype(np.float32)
    gold = blur(c*support[..., None], 1.6) / np.maximum(blur(support, 1.6)[..., None], .001)
    gold[gold[..., 2] < 80] = [77, 182, 221]
    reg = .06*(1-weight)**2
    clean = (weight*c + reg*gold)/(weight**2+reg)
    # The lower brass rim occasionally picks up the curtain's red as well.
    rim = (c[..., 2] > 1.85*c[..., 1]) & (c[..., 2] > 115)
    clean[rim] = .25*clean[rim] + .75*np.float32([17, 97, 156])
    fg[rect][zone] = byte(clean[zone])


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
    if s == '51w_s102':
        # A moving curtain-to-black boundary passes just behind the
        # thumb. Suppress the secondary edge only outside the hand.
        box = np.s_[242-y0:289-y0, 530-x0:580-x0]
        key = blur(unit((raw[box][..., 1]-90)/78), .85)
        outside = unit(-d[box]/2)*unit((.65-alpha[box])/.3)
        alpha[box] += outside*(np.minimum(alpha[box], key)-alpha[box])
    if s == '7':
        mix = unit((sy-358)/16)
        alpha += mix * (blur(m.astype(np.float32), .96)-alpha)
        conf[y > 368] = 0
        # A narrow slit through the bass reveals bright red curtain a few
        # pixels outside her sleeve. Solve the transition on jacket luminance.
        sleeve = unit((sx-917)/8)*unit((sy-228)/7)*unit((298-sy)/10)
        key = blur(unit((raw[..., 1]-91)/133), .84)
        alpha += sleeve * (np.minimum(alpha, key) - alpha)
    if s == '7w':
        # The moving player exposes a narrow stripe of scarlet directly
        # behind the elbow. Reject this second transition in the trimap.
        sleeve = unit((sx-931)/6)*unit((sy-232)/10)*unit((285-sy)/9)
        key = blur(unit((raw[..., 1]-55)/166), .62)
        alpha += sleeve * (np.minimum(alpha, key)-alpha)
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
        self.digest = fingerprint(path)
        self.profile = PROFILES.get(self.digest[:20])
        family = (self.profile or '').partition('_')[0]
        if family.rstrip('w') != s:
            raise ValueError(f'No matching take profile for {path.stem} ({self.digest[:20]})')
        self.out = OUT / path.stem
        record = self.out / 'meta.json'
        if record.exists():
            prior = json.loads(record.read_text()).get('sha256')
            if prior != self.digest and (prior or family.endswith('w')):
                raise ValueError(f'Stale take under {self.out}')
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
        if self.profile == '51w_s102':
            self.masks = masks_s102(self)
            self.gold = list(self.pool.map(lambda i: pendant_s102(self, i), self.frames))
        else:
            self.masks = list(self.pool.map(lambda i: anchor(self.profile, self.work[i], self.sam[i],
                                                             self.x, self.y, i), self.frames))
        if self.profile == '47':
            uncover_47(self)
        if self.profile == '8':
            uncover_8(self)
        if self.profile == '29' and self.ltx:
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
        if self.profile == '36':
            # Only the fingertips are visible on the left of the microphone
            # stand. The stand itself belongs to the plate, even inside her grip.
            tips = [(586,324,330), (583,324,333), (580,325,335),
                    (579,326,337), (579,325,336), (580,325,335),
                    (582,324,334), (585,322,334), (587,321,333)]
            for i, (x, y, bottom) in enumerate(tips, 80):
                poly = [(x,y), (591,y+1), (592,bottom+1), (x+3,bottom), (x,y+5)]
                cv.fillPoly(self.masks[i], [np.int32(poly)-[self.x,self.y]], 1)
        if self.profile == '51w':
            self.gold = [chain_key(self, i) for i in self.frames]
        if self.profile == '36w':
            self.grip = {i: microphone_hand(self, i) for i in range(15, 70)}
        self.room = None
        if self.s != '12' and not (self.profile == '29' and self.ltx):
            self.room = background(self.ims, self.masks)
        # Follow the repaired sleeves and cheek, not the motion of the
        # occluder. Evaluation still uses untouched source intensities.
        self.guide = ([cv.cvtColor(im, cv.COLOR_BGR2GRAY) for im in self.work]
                      if self.profile in ('8', '47', '51w', '51w_s102', '36w') else self.gray)

    def estimate(self, i):
        a, model = solve(self.profile, self.work[i], self.masks[i], self.room, self.x, self.y)
        if self.profile in ('51w', '51w_s102'):
            rect, zone, key = self.gold[i]
            a[rect][zone] = key[zone]
        if self.profile == '51w_s102' and i >= 110:
            # At contact the black silhouette gives no reliable colour
            # line. Ease into the observed curve on both sides of it.
            r = np.s_[174-self.y:218-self.y, 374-self.x:409-self.x]
            y, x = np.ogrid[174:218, 374:409]
            weight = unit((y-174)/10)*unit((218-y)/8)
            edge = unit((x-curl_s102(i, y)+2.4)/4.8)
            a[r] += weight * (edge-a[r])
        if self.profile == '7w':
            stand_crossing(self, i, a)
        if self.profile == '23w':
            r = np.s_[631-self.y:, 384-self.x:398-self.x]
            a[r] *= 1-blur(unit(self.ims[i][r][..., 2].astype(np.float32)/127), .55)
        if self.profile == '36w' and i in self.grip:
            rect, zone, key = self.grip[i]
            a[rect][zone] = key[zone]
        return a, model

    def plate(self, f):
        plate = comp.plate_frame(self.s, f)
        return (plate[8:712] if self.ltx else plate)[self.roi]

    def old(self, i):
        # Current edit mirrors the top and bottom eight lines before eroding.
        # All comparisons use the same native-size part as the saved matte.
        if self.ltx and (self.sam[i, -1].any() or self.sam[i, 0].any()):
            m = close(self.sam[i], 11, 1500)
            if self.s == '7':
                m = comp.legs_only(m.astype(bool), self.ims[i]).astype(np.uint8)
            pad = cv.copyMakeBorder(m, 8, 8, 0, 0, cv.BORDER_REFLECT)
            return blur(cv.erode(pad*255, np.ones((3, 3), np.uint8)), 1.5)[8:-8]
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
        if self.profile == '7':
            y, x = np.ogrid[self.y:self.y+a.shape[0], self.x:self.x+a.shape[1]]
            sleeve = unit((x-917)/8)*unit((y-228)/7)*unit((298-y)/10)
            w = sleeve * unit((1-a)*2.4)
            cloth = self.work[i][:, 908-self.x:916-self.x].mean(1)
            fg = byte(fg + w[..., None]*(cloth[:, None]-fg))
        if self.profile == '50':
            y, x = np.ogrid[self.y:self.y+a.shape[0], self.x:self.x+a.shape[1]]
            # For fractional skin, reduce residual poster colours. Match the
            # chroma of adjacent unoccluded fingers even across a printed line.
            w = unit((x-621)/17)*unit((y-358)/20)*unit((624-y)/12)*unit((.96-a)*1.8)
            fg = byte(fg + w[..., None] * (np.array([82, 123, 205], np.float32)-fg)*.78)
        if self.profile == '36':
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
        if self.profile == '8':
            y, x = np.ogrid[self.y:self.y+a.shape[0], self.x:self.x+a.shape[1]]
            cuff = (y > 350) & (y < 500) & ((x < 388) | (x > 530))
            spill = unit((37.-fg[..., 1])/23) * cuff * (1-a)
            fg[..., 2] = byte(fg[..., 2] * (1-spill))
        if self.profile in ('51w', '51w_s102'):
            recover_gold(self, i, a, fg)
        if self.profile == '36w' and i in self.grip:
            rect, zone, key = self.grip[i]
            raw = self.work[i][rect][zone].astype(np.float32)
            # Preserve shadows on the fingertips while suppressing red spill.
            skin = np.float32([125, 168, 222]) + (raw[:, 1:2]-168)*.76
            fg[rect][zone] = byte(.54*skin+.46*raw)
        if self.profile == '7w' and 10 <= i <= 19:
            r = np.s_[172-self.y:285-self.y, :838-self.x]
            w = unit((self.work[i][r][..., 2].astype(np.float32)-123)/96)*unit((1-a[r])*2)
            fg[r] = byte(fg[r]+w[..., None]*(self.work[i][r].astype(np.float32)-fg[r]))
        if self.profile == '7w':
            r = np.s_[232-self.y:285-self.y, 931-self.x:956-self.x]
            y, x = np.ogrid[232:285, 931:956]
            w = unit((x-931)/6)*unit((y-232)/10)*unit((285-y)/9)*unit((1-a[r])*2)
            cloth = self.ims[i][232-self.y:285-self.y, 926-self.x:932-self.x].mean(1)
            fg[r] = byte(fg[r]+w[..., None]*(cloth[:, None]-fg[r]))
        # The palette excludes green. Bound codec speckle and any hue overshoot.
        fg[..., 1] = np.minimum(fg[..., 1], np.maximum(fg[..., 0], fg[..., 2]))
        mask = byte(a*255)
        if self.profile == '51w_s102':
            # Weak, detached SAM specks near brass and the original bow.
            _, labels = cv.connectedComponents((mask > 0).astype(np.uint8))
            mask[labels != labels[329-self.y, 431-self.x]] = 0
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
    if t.profile == '8':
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


def chain_metrics(t, masks, lo, hi):
    """Measure the exposed strands below the loop and above the watch.
    Integrated opacity is independent of the chain's horizontal swing.
    """
    patch = np.s_[363-t.y:409-t.y, 570-t.x:637-t.x]
    widths = np.array([m[patch].sum(axis=1).mean(axis=0)/255 for m in masks[lo:hi+1]])
    changes = np.abs(np.diff(widths, axis=0)).mean(axis=0)

    def connected(m):
        # Check the dial belongs to the hand component on every native frame,
        # including the unused tail. Both boxes stay inside the subject ROI.
        _, ids = cv.connectedComponents((m[..., 2] >= 128).astype(np.uint8))
        dial = ids[445-t.y:531-t.y, 573-t.x:651-t.x]
        body = ids[329-t.y, 431-t.x]
        return bool(body and np.count_nonzero(dial == body) > 800)

    keys = ('sam', 'edit', 'new')
    if t.profile == '51w_s102':
        # Require the same component to cover substantial areas of both
        # palm and case. Limit the test to the pendant and hand, so the
        # nearby sleeve cannot give a disconnected strand a second path.
        def joined(m):
            crop = m[240-t.y:548-t.y, 566-t.x:656-t.x]
            result = []
            for a in cv.split(crop):
                _, ids = cv.connectedComponents((a >= 128).astype(np.uint8))
                dial = np.bincount(ids[220:, 15:].ravel())[1:]
                label = 1+int(dial.argmax()) if len(dial) else 0
                hand = ids[26:86, :54]
                result.append(bool(label and dial[label-1] >= 800 and
                                   np.count_nonzero(hand == label) >= 800))
            return result

        counts = np.sum(list(t.pool.map(joined, masks)), axis=0).tolist()
        return dict(mean_total_width_px=dict(zip(keys, widths.mean(axis=0))),
                    mean_absolute_width_change_px=dict(zip(keys, changes)),
                    dial_connected_frames=counts[2], connected_by_matte=dict(zip(keys, counts)),
                    tested_frames=len(masks), width_rows=[363, 408])
    return dict(mean_total_width_px=dict(zip(keys, widths.mean(axis=0))),
                mean_absolute_width_change_px=dict(zip(keys, changes)),
                dial_connected_frames=sum(t.pool.map(connected, masks)))


def measure(t):
    masks = list(t.pool.map(lambda i: cv.merge([255*t.sam[i], t.old(i),
                                              cv.imread(str(t.filenames(i)[0]), 0)[t.roi]]), t.frames))
    # Follow consecutive native frames through the last one used, including
    # LongCat frames between adjacent samples of the 24 fps edit.
    lo, hi = min(t.edit.values()), max(t.edit.values())
    if t.profile in ('51w', '51w_s102'):
        t.chain = chain_metrics(t, masks, lo, hi)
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
    '47w': [(20, (439,139,203), (382,317,206)),
            (52, (439,304,285), (515,332,209)),
            (100,(379,312,213), (465,289,212))],
    '8w': [(60, (457,178,248), (372,407,238)),
           (94, (481,167,228), (598,397,230)),
           (140,(364,422,256), (565,417,248))],
    '51w': [(87, (447,164,226), (421,324,223)),
            (110,(582,301,179), (610,419,255)),
            (117,(544,568,214), (594,460,170))],
    '51w_s102': [(90, (451,170,248), (405,299,210)),
                 (140, (570,300,186), (611,422,260)),
                 (183, (551,573,194), (609,473,155))],
    '4w': [(5, (892,202,279), (761,605,219)),
           (49, (889,216,303), (985,612,214)),
           (78, (786,472,220), (977,458,211))],
    '7w': [(15, (832,225,128), (900,159,130)),
           (27, (842,200,110), (900,251,134)),
           (73, (897,158,124), (915,300,142))],
    '12w': [(15, (546,147,218), (554,320,202)),
            (71, (545,315,184), (626,433,280)),
            (96, (688,182,204), (813,324,159))],
    '15w': [(10, (598,309,351), (437,519,222)),
            (67, (606,309,358), (768,512,235))],
    '23w': [(5, (396,154,231), (394,298,234)),
            (32, (306,341,213), (464,341,216))],
    '36w': [(17, (685,274,152), (612,298,126)),
            (42, (615,282,120), (731,376,166)),
            (69, (611,306,120), (692,275,126))],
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
    key = '29_open' if t.profile == '29' and t.ltx else t.profile
    rows = []
    for f, *crops in CROPS[key]:
        i = t.edit[f]
        a, fg = load_pair(t, i)
        base = comp.plate_frame(t.s, f)
        old, new = base.copy(), base.copy()
        for dst, op, rgb in [(old, t.old(i), t.ims[i]), (new, a, fg)]:
            canvas = dst[8:712] if t.ltx else dst
            af = op.astype(np.float32)[..., None]/255
            mix = canvas[t.roi]*(1-af) + rgb*af
            canvas[t.roi] = byte(mix) if dst is new else mix.astype(np.uint8)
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
    if t.profile == '8':
        method += ', curtain occlusions on cuffs filled from aligned take frames 184 and 23 (zero-based)'
    if t.profile == '47':
        method += ', cheek and shoulder occlusions filled from aligned take frames 21, 106 and 22 (zero-based)'
    if t.profile in NOTES:
        method += ', ' + NOTES[t.profile]
    meta = dict(shot=s, sha256=t.digest, profile=t.profile, take=str(path.relative_to(ROOT)), width=t.w, height=t.h,
                frames=t.n, fps=24 if t.ltx else 25, y=8 if t.ltx else 0,
                first_index=0, alpha='a_%04d.png gray uint8', foreground='fg_%04d.png straight BGR uint8 (OpenCV)',
                method=method, evaluated_take_indices=[min(t.edit.values()), max(t.edit.values())],
                metrics=metrics(stats), timing=timing)
    if t.profile in ('51w', '51w_s102'):
        meta['chain'] = t.chain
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
        meta = json.loads(record.read_text())
        digest = fingerprint(path)
        legacy = s in UNCHANGED and 'sha256' not in meta and PROFILES.get(digest[:20]) == s
        if not legacy and meta.get('sha256') != digest:
            raise ValueError(f'Incompatible files under {folder}, separate them before rebuilding')
        n = meta['frames']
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
            if s not in SHOTS and s not in UNCHANGED:
                ap.error(f'Expected a picked shot from {SHOTS + list(UNCHANGED)}')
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
