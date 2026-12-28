"""Afiş G için görsel varlıklar: kahraman fotoğraf, göl şeridi, eş yükselti çizgileri."""
import numpy as np
from PIL import Image, ImageFilter
GROUND = np.array([227, 241, 242], float)   # #e3f1f2
PX = 2  # pt başına piksel

def fade(img, top=None, bottom=None):
    a = np.asarray(img).astype(float); h = a.shape[0]
    w = np.ones(h)
    if bottom:
        y0 = h - int(h * bottom); t = np.clip((np.arange(h) - y0) / (h - y0), 0, 1)
        w = np.minimum(w, 1 - (t * t * (3 - 2 * t)))
    if top:
        y1 = int(h * top); t = np.clip(np.arange(h) / y1, 0, 1)
        w = np.minimum(w, t * t * (3 - 2 * t))
    w = w[:, None, None]
    return Image.fromarray((a * w + GROUND * (1 - w)).astype(np.uint8))

# Kahraman: Chaves, Tâmega Nehri
src = Image.open('/mnt/user-data/uploads/489b99eb-image.jpg').convert('RGB')
W, Hh = int(1417.5 * PX), 640 * PX
crop_h = int(src.width * Hh / W)
y0 = 300
hero = src.crop((0, y0, src.width, y0 + crop_h)).resize((W, Hh), Image.LANCZOS)
# başlık için sol üstü hafif koyulaştır (gökyüzü)
a = np.asarray(hero).astype(float)
yy, xx = np.mgrid[0:Hh, 0:W]
dark = np.maximum(np.clip(1 - xx / (W * .98), 0, 1) ** .9 * .80, np.clip(1 - yy / (Hh * .22), 0, 1) * .35) * np.clip(1.2 - yy / Hh, 0, 1)
blur = np.asarray(hero.filter(ImageFilter.GaussianBlur(14))).astype(float)
bm = np.clip(dark / .55, 0, 1)[..., None]
a = a * (1 - bm) + blur * bm
tint = np.array([6, 56, 66], float)
a = a * (1 - dark[..., None]) + tint * dark[..., None]
hero = fade(Image.fromarray(a.astype(np.uint8)), bottom=.22)
hero.save('g/hero.jpg', quality=88)

# Göl şeridi: Alto Rabagão (filigranı dışarıda bırak)
src = Image.open('/mnt/user-data/uploads/a98587ca-image.jpg').convert('RGB')
W2, H2 = W, 400 * PX
ch = int(src.width * H2 / W2)
lake = src.crop((0, 430, src.width, 430 + ch)).resize((W2, H2), Image.LANCZOS)
fade(lake, top=.45).save('g/lake.jpg', quality=88)
print('lake crop rows', 430, 430 + ch, 'of', src.height)

# Eş yükselti çizgileri (dekoratif)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
rng = np.random.default_rng(4)
f = gaussian_filter(rng.normal(size=(140, 100)), 11)
f = (f - f.min()) / (f.max() - f.min())
cs = plt.contour(np.linspace(0, 1417.5, 100), np.linspace(0, 1984.5, 140), f, levels=np.linspace(.04, .96, 26))
paths = []
for segs in cs.allsegs:
    for s in segs:
        if len(s) < 4: continue
        paths.append('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in s[::2]))
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1417.5 1984.5" preserveAspectRatio="none"><g fill="none" stroke="#0e8c99" stroke-opacity=".13" stroke-width="1.1">' + ''.join(f'<path d="{p}"/>' for p in paths) + '</g></svg>'
open('g/contours.svg', 'w').write(svg); print('contours', len(paths), len(svg))
