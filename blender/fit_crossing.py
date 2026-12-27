"""Register posed shot 12 guide contours to the HD composite matte (project Python)."""
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'scratch/codex/m6_08/crossing'
GUIDE = ROOT / 'assets/gen/blender/m4/plates/12/standin_mask'
ALPHA = ROOT / 'assets/gen/m4/matte/m4_12_s101'
cv2.setNumThreads(1)


def masks(frame):
    # Mirror the 704-to-720 extension and HD edge treatment in m4_composite.
    src = cv2.imread(str(GUIDE / f'12_{frame:03}.png'), 0)
    src = cv2.resize(src, (1920,1080)) > 127
    a = cv2.imread(str(ALPHA / f'a_{frame-1:04}.png'), 0).astype('f') / 255
    a = np.pad(a, ((8,8),(0,0)), mode='symmetric')
    a = cv2.resize(a,(1920,1080),interpolation=cv2.INTER_CUBIC).clip(0,1)
    a = cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    return src, cv2.GaussianBlur(a,(0,0),1.5) > .5


def distance(a):
    mask = cv2.resize(a[:,480:1440].astype('uint8'),(480,540), interpolation=cv2.INTER_AREA)
    return cv2.distanceTransform(mask,2,5)-cv2.distanceTransform(1-mask,2,5)


def register(src,target):
    # A smooth frontal displacement for the 3D mesh, in full-resolution pixels.
    a,b = map(distance,(src,target))
    xy = np.indices(a.shape,dtype='f')[::-1].transpose(1,2,0).copy()
    def sample(a,p):
        return cv2.remap(a,p,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    def blur(x,s):
        return cv2.GaussianBlur(x,(0,0),s)
    p = xy.copy()
    for scale, steps in ((9,8),(5,6),(2.5,5)):
        u = blur(a,scale*.52)
        v = blur(b,scale*.52)
        grad = np.stack(np.gradient(v)[::-1],axis=-1)
        # Suppress correspondences in empty space, including the holes at
        # the elbows which the segmentation closes on the opening frames.
        weight = np.exp(-.5*(a/(scale*1.5))**2)
        norm = blur(weight,scale)+.01
        for _ in range(steps):
            residual = (u-sample(v,p)).clip(-scale,scale)
            step = blur((weight*residual)[:,:,None]*sample(grad,p),scale)
            p = xy + blur(p-xy+.88*step/norm[:,:,None],scale*.28)
    return cv2.resize(p-xy,(160,180),interpolation=cv2.INTER_AREA)*2


if __name__ == '__main__':
    import sys
    frame = int(sys.argv[1])
    raw = np.load(DATA/f'raw{frame:03}.npy')
    guide, target = masks(frame)
    field = register(raw,target)
    np.save(DATA / f'{frame:03}.npy',field)

