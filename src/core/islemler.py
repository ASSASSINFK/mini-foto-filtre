import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def yukle(yol):
    img = Image.open(yol).convert("RGB")
    return np.array(img)


def kaydet(d, yol):
    Image.fromarray(d.astype(np.uint8)).save(yol)


def gri(d):
    # goz yesili daha fazla algiladigi icin agirlikli ortalama
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)


def parlaklik(d, miktar):
    # 0-255 disina tasmasin diye once int16, sonra clip
    yeni = d.astype(np.int16) + miktar
    return np.clip(yeni, 0, 255).astype(np.uint8)


def negatif(d):
    return (255 - d).astype(np.uint8)


def esik(d, t=128):
    g = gri(d)[:, :, 0]
    sb = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([sb, sb, sb], axis=2)


def sepya(d):
    r = d[:, :, 0].astype(np.float32)
    g = d[:, :, 1].astype(np.float32)
    b = d[:, :, 2].astype(np.float32)

    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b

    cikti = np.stack([yr, yg, yb], axis=2)
    return np.clip(cikti, 0, 255).astype(np.uint8)


def bulanik(d, yaricap=3):
    img = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(img)


def kenar(d):
    img = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(img).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def keskinlestir(d):
    img = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(img)


def dondur(d):
    return np.rot90(d, k=-1).copy()


def aynala(d):
    return np.fliplr(d).copy()


def damga(d, metin="© Feramuz"):
    metin = metin.strip()
    if not metin:
        return d.copy()

    im = Image.fromarray(d).convert("RGBA")
    w, h = im.size
    katman = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)

    boyut = max(14, int(h * 0.06))
    try:
        font = ImageFont.truetype("arial.ttf", boyut)
    except OSError:
        font = ImageFont.load_default()

    kutu = ciz.textbbox((0, 0), metin, font=font)
    tw = kutu[2] - kutu[0]
    th = kutu[3] - kutu[1]

    pad_x, pad_y = 8, 5
    x1 = max(4, w - tw - pad_x * 2 - 8)
    y1 = max(4, h - th - pad_y * 2 - 8)
    x2 = min(w - 4, x1 + tw + pad_x * 2)
    y2 = min(h - 4, y1 + th + pad_y * 2)

    ciz.rectangle([x1, y1, x2, y2], fill=(0, 0, 0, 120))
    ciz.text((x1 + pad_x - kutu[0], y1 + pad_y - kutu[1]), metin, font=font, fill=(255, 255, 255, 235))

    return np.array(Image.alpha_composite(im, katman).convert("RGB"))
def histogram_hesapla(d):
    # her renk kanali ve gri ton icin 0-255 arasi piksel sayilarini cikar
    r_hist, _ = np.histogram(d[:, :, 0], bins=256, range=(0, 256))
    g_hist, _ = np.histogram(d[:, :, 1], bins=256, range=(0, 256))
    b_hist, _ = np.histogram(d[:, :, 2], bins=256, range=(0, 256))
    gri_d = gri(d)[:, :, 0]
    l_hist, _ = np.histogram(gri_d, bins=256, range=(0, 256))
    return r_hist, g_hist, b_hist, l_hist