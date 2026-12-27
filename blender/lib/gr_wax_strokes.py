"""Close-up lipstick masters for 16 and 34 only.

Run with project Python. The original mirror library keeps the same masters
for every other view. Use its millimetre layout, spelling and page size.
"""
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from gr_rouge import S, W, H, U, rng, DEST, SPEC, FIRST, FRESH, noise

REDS = ["980a22", "c0192c", "b91335", "821331", "d93629", "a21532", "b00820", "70112e", "c52425"]

# Centre lines for the gestures on this prop, in tenths of a capital.
# A slash lifts the stick. A colon keeps a corner rather than rounding it.
TRACES = {
    'I':(3,'1,0 1,10'),
    'G':(8,'7,2 5,0 2,1 0,5 1,9 4,10 7,8/4,6:7,6:7,10'),
    'N':(8,'0,10:0,0:7,10:7,0'),
    'O':(8,'5,0 2,0 0,4 1,9 4,10 7,8 7,3 5,0 3,0'),
    'R':(7,'0,10:0,0/0,0 5,0 6,2 5,4 0,5:6,10'),
    'E':(7,'6,0:0,0:0,10:6,10/0,5:5,5'),
    'A':(8,'0,10:3,0:7,10/1,6:6,6'),
    'L':(6,'0,0:0,10:5,10'),
    'P':(7,'0,10 0,0/0,0 4,0 6,2 5,5 0,5'),
    'V':(8,'0,0:3,10:7,0'),
    'U':(8,'0,0 0,7 1,10 5,10 7,8 7,0'),
    'S':(7,'6,1 3,0 0,2 1,4 5,6 6,8 4,10 1,10 0,9'),
    'T':(7,'0,0:6,0/3,0 3,10'),
    'C':(7,'6,1 3,0 0,3 0,8 3,10 6,9'),
    'g':(6,'5,5 3,3 0,5 0,9 3,10 5,7/5,3 5,11 4,14 1,14 0,13'),
    'n':(6,'0,3:0,10/0,7 2,4 4,3 5,5 5,10'),
    'o':(6,'3,3 0,5 0,9 3,10 5,8 5,5 3,3 2,3'),
    'r':(5,'0,3:0,10/0,7 2,4 4,3'),
    'e':(6,'0,7 4,6 5,4 3,3 0,5 0,9 2,10 5,9'),
    'a':(6,'5,5 3,3 0,5 0,9 2,10 5,7/5,3 5,9 6,10'),
    'l':(2,'0,0 0,8 1,10'),
    'p':(6,'0,3 0,14/0,5 3,3 5,4 5,8 3,10 0,9'),
    'v':(6,'0,3:2,10:5,3'),
    'i':(2,'0,4 0,10/0,0 0,0.5'),
    'u':(6,'0,3 0,9 2,10 5,8 5,3/5,4 5,10'),
    's':(5,'4,4 2,3 0,5 1,6 4,8 3,10 0,10'),
    't':(5,'2,1 2,9 3,10 4,9/0,4 4,4'),
    'c':(6,'5,4 2,3 0,6 1,10 5,9'),
}
LOOPS = {
    'l':(4,'0,7 3,2 2,0 0,3 0,9 2,10 4,8'),
    'g':(6,'5,5 3,3 0,6 0,9 2,10 5,6:5,3 5,10 4,14 2,15 1,13 6,9'),
    'r':(5,'0,4:0,10/0,8 2,4 4,4'),
    's':(6,'-1,8 3,3 4,6 4,9 2,10 0,9 3,10 6,8'),
    'i':(3,'0,4 0,9 1,10 3,8/0,1 0,0'),
    'v':(6,'0,3 1,9 2,10 4,7 5,3'),
    'o':(6,'3,3 0,5 0,9 2,10 5,8 5,4 3,3 3,5 5,6'),
    'n':(7,'0,3:0,10 2,5 4,3 5,4 5,9 6,10 7,9'),
    'I':(5,'-1,1 2,0 5,0/2,0 2,7 1,10/0,10 4,10'),
}


def points(path):
    from scipy.interpolate import CubicSpline
    chain = []
    for seg in path.split(':'):
        pts = [list(map(float, p.split(','))) for p in seg.split()]
        if chain:
            pts.insert(0,chain.pop())
        if len(pts)==1:
            chain.extend(pts)
            continue
        t = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        chain.extend(CubicSpline(t,pts,bc_type='natural')(np.linspace(0,t[-1],int(6*t[-1])+2)))
    return np.array(chain)


def drag(field, pts, width, angle):
    # Transform to the worn, angled end of the stick. Follow the contact
    # patch round each bend, thinning the pigment along grooves in the wax.
    from scipy.spatial import cKDTree
    cs,sn = np.cos(angle),np.sin(angle)
    basis = np.array([[cs,-sn],[sn,cs]]) / [width*.50,width*U(.35,.45)]
    x,y = np.floor(pts.min(0)-width).astype(int).clip(0)
    r,b = np.ceil(pts.max(0)+width).astype(int)
    patch = field[y:b,x:r]
    grid = np.indices(patch.shape).reshape(2,-1)[::-1].T+[x,y]
    curve = pts @ basis
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    n = max(4,int(length[-1]*1.9))
    path = np.stack([np.interp(np.linspace(0,length[-1],n),length,col) for col in curve.T],axis=1)
    tangent = np.gradient(path,axis=0)
    tangent /= np.maximum(.0001,np.linalg.norm(tangent,axis=1)[:,None])
    uv = grid @ basis
    dist,idx = cKDTree(path).query(uv)
    turn = np.linalg.norm(nd.gaussian_filter1d(tangent,7,axis=0),axis=1)
    contact = np.exp(-np.minimum(np.arange(n),np.arange(n)[::-1])/(1.35*width))
    load = np.interp(np.arange(n),np.linspace(0,n,max(3,int(n/72))),U(.75,1.07,max(3,int(n/72))))
    load += .30*contact + np.clip(1-turn,0,.34)
    transverse = ((uv-path[idx]) * tangent[idx,::-1] * [-1,1]).sum(1)
    ridges = U(-.18,.19,22)
    ridges[rng.choice(22,3,replace=False)] -= U(.22,.56)
    grooves = np.interp(transverse,np.linspace(-1,1,22),ridges)
    grain = rng.normal(0,.06,len(idx))
    pressure = load[idx]
    radius = .77 + .23*pressure + .24*grooves + grain
    coverage = np.clip((radius-dist)*5+.52,0,1)
    # Short dry streaks in the interior. A start or a pause deposits wax
    # across those grooves again, as do overlapping strokes.
    travel = idx * length[-1] / (max(1,n-1)*width)
    track = transverse + .048*np.sin(travel*2 + angle)
    comb = np.exp(-((track - .16*np.cos(angle*5) - .23)/.15)**2)
    comb += .74*np.exp(-((track+.42)/.10)**2)
    skip = np.sin(3.1*travel+width) * .5 + .5
    drag_out = (.21+.63*skip)*comb + .12*skip
    drag_out *= np.clip(1.08-contact[idx]-3*(1-turn[idx]),0,1)
    film = coverage * np.clip(pressure+grooves+grain-.07*dist-drag_out,.065,1)
    patch += (1-patch)*film.reshape(patch.shape)


def write(page,x,y,width,angle,hand,case,ink,br,age=0):
    text = SPEC["lines"][case].split()
    lines = [" ".join(part) for part in ([text[:br],text[br:]] if br else [text])]
    slant = [.01,-.06,.25,.305,.09,.15,.32][hand]
    loop = hand in (0,3,6)
    alphabet = TRACES | LOOPS if loop else TRACES
    gap = [1.12,1.73,.93,.92,1.55,1.38,.81][hand]
    def advance(c):
        return (6 if c==' ' else alphabet[c][0]+gap)
    lengths = [sum(map(advance,line)) for line in lines]
    unit = width*S/(max(lengths)+4)
    tall = unit*[.90,1.02,1.04,.88,.92,1.03,.90][hand]
    tall = min(tall, (10.6 if br else 13.8)*S)
    thick = np.clip(unit*1.35,5.4*S,7.85*S)
    tilt = U(-1.13,-.46)
    w = int(width*S+140)
    h = int(tall*(20+16*(len(lines)-1))+100)
    a = np.zeros((h,w),dtype='f')
    for line_index,line in enumerate(lines):
        pen = (w-unit*lengths[line_index])/2
        level = (h-tall*(13+16*(len(lines)-1)))/2 + line_index*16*tall
        phase = U(0,6.28)
        tail = None
        for c in line:
            if c==' ':
                pen += advance(c)*unit
                tail = None
                continue
            strokes = alphabet[c][1]
            scale = U(.92,1.07)*tall
            lean = slant + U(-.085,.085)
            shift = level + U(-.45,.45)*tall + .50*tall*np.sin(pen*.009+phase)
            for j,path in enumerate(strokes.split('/')):
                pts = points(path)
                px,py = pts.T
                px = pen + unit*px + (10-py)*lean*tall
                py = shift + py*scale
                stroke = np.stack((px,py),axis=1)
                if loop and j==0 and tail is not None and c in 'lveu' and U()<.68:
                    drag(a,np.array([tail,stroke[0]]),thick*.91,tilt)
                if j==0:
                    tail = stroke[-1] if pts[-1,1]>=7.5 and c not in 'pr' else None
                drag(a,stroke,U(.96,1.02)*thick,tilt+U(-.23,.23))
            pen += advance(c)*unit
    v,u = np.indices(a.shape,dtype='f')
    u += noise(a.shape,47,58)*1.85 + .54*noise(a.shape,5,6)
    v += noise(a.shape,33,60)*1.63 + .45*noise(a.shape,4,7)
    a = nd.map_coordinates(a,(v,u),order=1)
    deposit = a.copy()

    if age:
        # A sleeve picks up the old wax in a shallow arc and leaves streaks
        # where it turns back.
        v += 0.000037 * (u - w * 0.48) ** 2
        brushed = nd.uniform_filter1d(a, 136, axis=1)
        shear = nd.map_coordinates(brushed, (v, u - 53), order=1)
        wipe = np.clip(noise(a.shape, 237, 48) * 0.47 + 0.74, 0, 1)
        a = a * (1 - wipe * 0.84) + shear * wipe * np.clip(
            0.86 + 0.74 * noise(a.shape, 106, 2), 0.04, 1.8
        )
    rgba = np.zeros((h, w, 4), dtype="uint8")
    tint = np.array(list(bytes.fromhex(REDS[ink])))
    gain = np.clip(1.09 - 0.21 * deposit + 0.048 * noise(a.shape, 8, 4), 0.81, 1.19)
    rgba[:, :, :3] = np.minimum(255, tint * gain[:, :, None])
    rgba[:, :, 3] = np.clip(a * (199 if age else 255), 0, 255)
    patch = Image.fromarray(rgba).rotate(angle, Image.Resampling.BICUBIC, expand=True)
    page.alpha_composite(patch, (round(x * S - patch.width / 2), round(y * S - patch.height / 2)))


def main():
    page = Image.new("RGBA", (W, H))
    for args in FIRST:
        write(page, *args)
    page.save(DEST / "drag16.png", compress_level=2)
    # The original nine hands survive under the new inscriptions, picked
    # up and streaked by a sleeve. Do not add any more background text.
    page = Image.new("RGBA", (W, H))
    for args in FIRST:
        write(page, *args, age=1)
    page.putalpha(page.getchannel("A").point(lambda a: a * 0.48))
    for args in FRESH:
        write(page, *args)
    page.save(DEST / "drag34.png", compress_level=2)


if __name__ == "__main__":
    main()
