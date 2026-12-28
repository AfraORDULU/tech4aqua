"""Afiş H görselleri: sol üst göl, sağ alt nehir (saydam kenarlı PNG)."""
import numpy as np
from PIL import Image, ImageFilter
PX = 2
def soft(img, fx, fy, corner):
    """corner='tl': sağa ve aşağı doğru saydamlaşır; 'br': sola ve yukarı doğru."""
    w, h = img.size
    x = np.linspace(0, 1, w)[None, :]; y = np.linspace(0, 1, h)[:, None]
    if corner == 'br': x, y = 1 - x, 1 - y
    s = lambda t, a: np.clip((1 - t) / a, 0, 1)
    ax = s(x, fx); ay = s(y, fy)
    al = (ax * ay) ** 1.2
    al = al * al * (3 - 2 * al)
    # saydamlaşan kısım hafif bulanık
    sharp = np.asarray(img).astype(float); blur = np.asarray(img.filter(ImageFilter.GaussianBlur(10))).astype(float)
    m = np.clip(al / .7, 0, 1)[..., None]
    rgb = sharp * m + blur * (1 - m)
    return Image.fromarray(np.dstack([rgb, al[..., None] * 255]).astype(np.uint8), 'RGBA')

lake = Image.open('/mnt/user-data/uploads/a98587ca-image.jpg').convert('RGB')
W, H = 800 * PX, 250 * PX
ch = int(lake.width * 0.80 * H / W)
cw = int(lake.width * 0.80)
c = lake.crop((0, 380, cw, 380 + ch)).resize((W, H), Image.LANCZOS)
# laciverte yakın ton
a = np.asarray(c).astype(float); nav = np.array([12, 42, 64.]); a = a * .62 + nav * .38
soft(Image.fromarray(a.astype(np.uint8)), .62, .55, 'tl').save('g/h_lake.png')

riv = Image.open('/mnt/user-data/uploads/489b99eb-image.jpg').convert('RGB')
W2, H2 = 420 * PX, 470 * PX
cw2 = 1150; ch2 = int(cw2 * H2 / W2)
c2 = riv.crop((0, 1717 - ch2, cw2, 1717)).resize((W2, H2), Image.LANCZOS)
soft(c2, .70, .60, 'br').save('g/h_river.png')
print(ch2)
