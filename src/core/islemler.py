import numpy as np
from PIL import Image


def yukle(yol: str) -> np.ndarray:
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    Image.fromarray(d.astype(np.uint8)).save(yol)

import numpy as np


def gri(d: np.ndarray) -> np.ndarray:
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2) 

def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)



def yukle(yol: str) -> np.ndarray:
    """Dosyadan oku, RGB'ye çevir, numpy dizisi döndür."""
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    """numpy dizisini dosyaya yaz."""
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(d.astype(np.uint8)).save(yol)


def gri(d: np.ndarray) -> np.ndarray:
    """Gri tonlama. Göz yeşili en çok, maviyi en az görür; bu yüzden ağırlıklı ortalama: 0.299*R + 0.587*G + 0.114*B."""
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = np.clip(g, 0, 255).astype(np.uint8)
    return np.stack([g, g, g], axis=2)


def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    """Her piksele 'miktar' ekle/çıkar. 0-255 dışına taşmayı 'clip' önler."""
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d: np.ndarray) -> np.ndarray:
    """Negatif: her değeri 255'ten çıkar. Siyah↔beyaz, renkler tersine döner."""
    return (255 - d.astype(np.int16)).clip(0, 255).astype(np.uint8)


def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    """Eşikleme: önce gri yap, sonra her piksel t'den büyükse BEYAZ değilse SİYAH."""
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


def sepya(d: np.ndarray) -> np.ndarray:
    """Sepya (eski fotoğraf tonu): her kanalı üç kanalın ağırlıklı toplamıyla yeniden hesapla."""
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


def bulanik(d: np.ndarray, yaricap: float = 3) -> np.ndarray:
    """Bulanıklaştırma (Gauss)."""
    im = Image.fromarray(d.astype(np.uint8)).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)


def kenar(d: np.ndarray) -> np.ndarray:
    """Kenar bulma: komşu pikseller arasındaki ani değişimleri işaretler."""
    im = Image.fromarray(d.astype(np.uint8)).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def damga(d: np.ndarray, metin: str = "© Foto Filtre") -> np.ndarray:
    """Alt şeride yarı saydam damga ekler."""
    im = Image.fromarray(d.astype(np.uint8)).convert("RGBA")
    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)

    w, h = im.size
    serit_yukseklik = max(24, h // 10)
    ciz.rectangle([0, h - serit_yukseklik, w, h], fill=(0, 0, 0, 110))
    ciz.text((12, h - serit_yukseklik + 6), metin, fill=(255, 255, 255, 235))

    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


def dondur(d: np.ndarray) -> np.ndarray:
    """90° saat yönünde döndür."""
    return np.rot90(d, k=-1).copy()


def aynala(d: np.ndarray) -> np.ndarray:
    """Yatay aynalama (sağ-sol ters çevir)."""
    return np.fliplr(d).copy()


def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Keskinleştirme."""
    im = Image.fromarray(d.astype(np.uint8)).filter(ImageFilter.SHARPEN)
    return np.array(im)