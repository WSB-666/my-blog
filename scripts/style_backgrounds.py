"""Give the existing landscapes a restrained painted finish; keep originals intact."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1] / 'static' / 'img'


def paint(source, destination, dark=False):
    im = Image.open(ROOT / source).convert('RGB')
    im = im.resize((1920, 1080), Image.Resampling.LANCZOS)
    # Simplify fine detail into broader color patches without changing the scene.
    patches = im.resize((960, 540), Image.Resampling.LANCZOS)
    patches = patches.filter(ImageFilter.ModeFilter(5)).filter(ImageFilter.MedianFilter(3))
    patches = patches.quantize(colors=64 if dark else 80).convert('RGB')
    patches = patches.resize(im.size, Image.Resampling.BICUBIC)
    im = Image.blend(im, patches, .48)
    im = ImageEnhance.Color(im).enhance(.88 if dark else 1.1)
    im = ImageEnhance.Contrast(im).enhance(.95 if dark else 1.12)
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    x, y = xx / w, yy / h
    if not dark:
        # Warm reflected light and a hint of lilac in the distant mist.
        glow = np.exp(-((x-.77)**2/.12 + (y-.16)**2/.09)) * .22
        mist = np.exp(-((x-.24)**2/.15 + (y-.57)**2/.025)) * .065
        a = a*(1-glow[..., None]) + np.array([255, 224, 185])*glow[..., None]
        a = a*(1-mist[..., None]) + np.array([218, 205, 233])*mist[..., None]
    else:
        a = a * np.array([.94, 1.03, .95])
    # Low-amplitude, directional grain resembles a woven canvas and bristle marks.
    rng = np.random.default_rng(31 if dark else 21)
    coarse = Image.fromarray(rng.integers(0, 256, (270, 160), dtype=np.uint8))
    coarse = np.asarray(coarse.resize((w, h), Image.Resampling.BICUBIC)).astype(float)/255-.5
    weave = np.sin(xx*2.55)*np.sin(yy*2.1)*.65
    grain = rng.normal(0, .65, (h,w))
    a += (coarse*3.4 + weave + grain)[..., None]
    Image.fromarray(np.uint8(np.clip(a,0,255))).save(ROOT / destination, 'WEBP', quality=88, method=6)


if __name__ == '__main__':
    paint('background-fresh.jpg', 'background-storybook-light.webp')
    paint('background-aurora.jpg', 'background-storybook-dark.webp', dark=True)
