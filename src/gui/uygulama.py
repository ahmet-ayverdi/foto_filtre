from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import numpy as np
from PIL import Image, ImageTk

from src.core import islemler as F


class FotoFiltreUygulamasi:
    def __init__(self, kok: tk.Tk, baslangic_yol: str = "ornek/manzara.png") -> None:
        self.kok = kok
        self.kok.title("Mini Foto Filtre")
        self.kok.minsize(560, 520)

        self.dosya_adi: str = Path(baslangic_yol).name if Path(baslangic_yol).exists() else "varsayilan"
        self.orijinal: np.ndarray = self._varsayilan_yukle(baslangic_yol)
        self.dizi: np.ndarray = self.orijinal.copy()
        self.taban: np.ndarray = self.orijinal.copy()
        self.tk_resim: ImageTk.PhotoImage | None = None
        self._kaydirici_guncelleniyor: bool = False

        # Alt sabit alanlar (pencere küçülse bile kaybolmasın)
        self.durum_etiketi = tk.Label(kok, text="Hazır", anchor="w", relief="sunken", bd=1)
        self.durum_etiketi.pack(side="bottom", fill="x", padx=8, pady=(0, 6))

        kaydirici_cerceve = tk.Frame(kok)
        kaydirici_cerceve.pack(side="bottom", fill="x", padx=8, pady=4)
        tk.Label(kaydirici_cerceve, text="Parlaklık").pack(side="left", padx=(0, 6))
        self.kaydirici = tk.Scale(
            kaydirici_cerceve,
            from_=-100,
            to=100,
            orient="horizontal",
            command=self.kaydir,
        )
        self.kaydirici.pack(side="left", fill="x", expand=True)

        damga_cerceve = tk.Frame(kok)
        damga_cerceve.pack(side="bottom", fill="x", padx=8, pady=4)
        self.damga_metni = tk.Entry(damga_cerceve, width=24)
        self.damga_metni.insert(0, "© Adınız")
        self.damga_metni.pack(side="left", padx=(0, 6))
        tk.Button(damga_cerceve, text="Damga Ekle", command=self.damgala).pack(side="left")

        alt_filtre_cerceve = tk.Frame(kok)
        alt_filtre_cerceve.pack(side="bottom", pady=2)
        self._buton_ekle(alt_filtre_cerceve, [
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),
            ("Sepya", lambda: self.uygula(F.sepya)),
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),
            ("Kenar", lambda: self.uygula(F.kenar)),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
        ])

        orta_filtre_cerceve = tk.Frame(kok)
        orta_filtre_cerceve.pack(side="bottom", pady=2)
        self._buton_ekle(orta_filtre_cerceve, [
            ("Gri", lambda: self.uygula(F.gri)),
            ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40))),
            ("Karart -", lambda: self.uygula(lambda d: F.parlaklik(d, -40))),
            ("Negatif", lambda: self.uygula(F.negatif)),
        ])

        # Üst çubuk
        ust_cerceve = tk.Frame(kok)
        ust_cerceve.pack(side="top", pady=(8, 4))
        self._buton_ekle(ust_cerceve, [
            ("📂 Aç", self.ac),
            ("↩ Sıfırla", self.sifirla),
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
            ("💾 Kaydet", self.kaydet),
        ])

        # Resim önizleme alanı
        self.resim_etiketi = tk.Label(kok)
        self.resim_etiketi.pack(side="top", fill="both", expand=True, padx=8, pady=4)

        self.goster()

    def _varsayilan_yukle(self, yol: str) -> np.ndarray:
        if Path(yol).exists():
            return F.yukle(yol)
        return np.full((240, 320, 3), 220, dtype=np.uint8)

    def _buton_ekle(self, cerceve: tk.Frame, ogeler: list[tuple[str, object]]) -> None:
        for metin, komut in ogeler:
            tk.Button(cerceve, text=metin, width=12, command=komut).pack(side="left", padx=3, pady=2)

    def _kaydirici_sifirla(self) -> None:
        self._kaydirici_guncelleniyor = True
        self.kaydirici.set(0)
        self._kaydirici_guncelleniyor = False

    def goster(self) -> None:
        im = Image.fromarray(self.dizi.astype(np.uint8))
        max_w, max_h = 640, 340
        oran = min(max_w / im.width, max_h / im.height, 1.0)
        if oran < 1.0:
            im = im.resize(
                (max(1, int(im.width * oran)), max(1, int(im.height * oran))),
                Image.Resampling.LANCZOS,
            )
        self.tk_resim = ImageTk.PhotoImage(im)
        self.resim_etiketi.config(image=self.tk_resim)

        h, w = self.dizi.shape[:2]
        self.durum_etiketi.config(text=f"Açıldı: {self.dosya_adi} · {w}×{h} piksel")

    def uygula(self, fn) -> None:
        self.dizi = fn(self.dizi)
        self.taban = self.dizi.copy()
        self._kaydirici_sifirla()
        self.goster()

    def kaydir(self, deger: str) -> None:
        if self._kaydirici_guncelleniyor:
            return
        self.dizi = F.parlaklik(self.taban, int(float(deger)))
        self.goster()

    def damgala(self) -> None:
        metin = self.damga_metni.get()
        self.dizi = F.damga(self.dizi, metin)
        self.taban = self.dizi.copy()
        self._kaydirici_sifirla()
        self.goster()

    def ac(self) -> None:
        yol = filedialog.askopenfilename(
            filetypes=[("Görseller", "*.png *.jpg *.jpeg *.bmp"), ("Tüm dosyalar", "*.*")]
        )
        if yol:
            try:
                self.orijinal = F.yukle(yol)
            except Exception as exc:
                messagebox.showerror("Hata", f"Dosya açılamadı:\n{exc}")
                return
            self.dosya_adi = Path(yol).name
            self.dizi = self.orijinal.copy()
            self.taban = self.orijinal.copy()
            self._kaydirici_sifirla()
            self.goster()

    def sifirla(self) -> None:
        self.dizi = self.orijinal.copy()
        self.taban = self.orijinal.copy()
        self._kaydirici_sifirla()
        self.goster()

    def kaydet(self) -> None:
        yol = filedialog.asksaveasfilename(defaultextension=".png")
        if yol:
            F.kaydet(self.dizi, yol)
            self.durum_etiketi.config(text=f"Kaydedildi: {Path(yol).name}")


def calistir(baslangic_yol: str = "ornek/manzara.png") -> None:
    kok = tk.Tk()
    FotoFiltreUygulamasi(kok, baslangic_yol=baslangic_yol)
    kok.mainloop()