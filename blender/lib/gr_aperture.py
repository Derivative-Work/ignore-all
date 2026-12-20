"""Resolve shot 18's Cycles holdout into the warm plate and linear coverage PNG."""

from pathlib import Path
import sys
from PIL import Image, ImageOps

p = Path(sys.argv[1])
with Image.open(p) as rgba:
    alpha = rgba.getchannel("A")
    mask = ImageOps.invert(alpha)
    plate = Image.new("RGB", rgba.size, (252, 237, 213))
    plate.paste(rgba.convert("RGB"), mask=alpha)
mask.save(p.with_name(p.stem + "_mask.png"), compress_level=2)
plate.save(p, compress_level=2)
