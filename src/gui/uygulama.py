import os
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk

from src.core import islemler as F

# koyu yesil / arduvaz tema
ARKA = "#141d1a"
KART = "#1f2e28"
KART_AKTIF = "#2b4238"
VURGU = "#2e6f56"
GERI_RENK = "#3e4e47"
GIRIS_BG = "#0e1512"
YAZI = "#edf4f0"
SOLUK = "#9fb3aa"


class Uygulama:
    def __init__(self, kok):
        self.kok = kok
        self.kok.title("Mini Foto Filtre")
        self.kok.configure(bg=ARKA, padx=14, pady=12)

        self.orijinal = None
        self.taban = None
        self.dizi = None
        self.dosya_adi = ""
        self.gecmis = []
        self.tk_resim = None
        self._sessiz_kaydir = False

        self.resim_etiketi = tk.Label(
            kok,
            bg=GIRIS_BG,
            fg=SOLUK,
            text="Görsel yüklemek için 'Aç' butonuna tıkla",
            width=48,
            height=15,
        )
        self.resim_etiketi.pack(pady=(0, 10))

        ust_bar = self._buton_cubugu([
            ("Aç", self.ac),
            ("Geri Al", self.geri_al),
            ("Sıfırla", self.sifirla),
            ("Döndür", lambda: self.uygula(F.dondur, "Döndürüldü")),
            ("Aynala", lambda: self.uygula(F.aynala, "Aynalandı")),
            ("Kaydet", self.kaydet),
        ])
        self.geri_butonu = ust_bar[1]
        self.geri_butonu.configure(bg=GERI_RENK)
        self._geri_butonunu_guncelle()

        self._buton_cubugu([
            ("Gri", lambda: self.uygula(F.gri, "Gri ton")),
            ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40), "Parlatıldı")),
            ("Karart -", lambda: self.uygula(lambda d: F.parlaklik(d, -40), "Karartıldı")),
            ("Negatif", lambda: self.uygula(F.negatif, "Negatif")),
        ])

        self._buton_cubugu([
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128), "Eşikleme")),
            ("Sepya", lambda: self.uygula(F.sepya, "Sepya")),
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3), "Bulanıklaştırıldı")),
            ("Kenar", lambda: self.uygula(F.kenar, "Kenar bulma")),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir, "Keskinleştirildi")),
            ("Histogram", self.histogram_goster),
        ])

        damga_cerceve = tk.Frame(kok, bg=ARKA)
        damga_cerceve.pack(pady=6)

        self.damga_metni = tk.Entry(
            damga_cerceve,
            width=24,
            bg=GIRIS_BG,
            fg=YAZI,
            insertbackground=YAZI,
            relief="flat",
            font=("Segoe UI", 10),
        )
        self.damga_metni.insert(0, "© Feramuz")
        self.damga_metni.pack(side="left", padx=(0, 8), ipady=5)

        tk.Button(
            damga_cerceve,
            text="Damga Ekle",
            command=self.damgala,
            bg=VURGU,
            fg=YAZI,
            activebackground="#398568",
            activeforeground=YAZI,
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
        ).pack(side="left")

        kaydir_cerceve = tk.Frame(kok, bg=ARKA)
        kaydir_cerceve.pack(fill="x", pady=(6, 4))

        tk.Label(kaydir_cerceve, text="Parlaklık", bg=ARKA, fg=SOLUK).pack(side="left", padx=(0, 10))
        self.kaydirici = tk.Scale(
            kaydir_cerceve,
            from_=-100,
            to=100,
            orient="horizontal",
            bg=ARKA,
            fg=YAZI,
            troughcolor=GIRIS_BG,
            highlightthickness=0,
            activebackground=VURGU,
            command=self.kaydir,
        )
        self.kaydirici.pack(side="left", fill="x", expand=True)

        self.durum = tk.Label(kok, text="Hazır", bg=ARKA, fg=SOLUK, anchor="w")
        self.durum.pack(fill="x", pady=(6, 0))

        # ornek foto varsa acilista direkt yukle
        varsayilan_yol = os.path.join("ornek", "595064.jpg")
        if os.path.exists(varsayilan_yol):
            self._dosyadan_yukle(varsayilan_yol)

    def _buton_cubugu(self, ogeler):
        cerceve = tk.Frame(self.kok, bg=ARKA)
        cerceve.pack(pady=3)
        butonlar = []
        for yazi, komut in ogeler:
            btn = tk.Button(
                cerceve,
                text=yazi,
                command=komut,
                bg=KART,
                fg=YAZI,
                activebackground=KART_AKTIF,
                activeforeground=YAZI,
                relief="flat",
                padx=11,
                pady=6,
                cursor="hand2",
            )
            btn.pack(side="left", padx=3)
            butonlar.append(btn)
        return butonlar

    def _dosyadan_yukle(self, yol):
        self.orijinal = F.yukle(yol)
        self.taban = self.orijinal.copy()
        self.dizi = self.orijinal.copy()
        self.dosya_adi = os.path.basename(yol)
        self.gecmis.clear()
        self._geri_butonunu_guncelle()
        self._kaydirici_sifirla()
        self.goster()
        h, w = self.dizi.shape[:2]
        self.durum.configure(text=f"Açıldı: {self.dosya_adi} · {w}x{h} piksel")

    def _kaydirici_sifirla(self):
        self._sessiz_kaydir = True
        self.kaydirici.set(0)
        self._sessiz_kaydir = False

    def _gecmise_kaydet(self):
        if self.dizi is None:
            return
        self.gecmis.append(self.dizi.copy())
        if len(self.gecmis) > 20:
            self.gecmis.pop(0)
        self._geri_butonunu_guncelle()

    def _geri_butonunu_guncelle(self):
        sayi = len(self.gecmis)
        self.geri_butonu.configure(text=f"Geri Al ({sayi})" if sayi else "Geri Al")

    def goster(self):
        if self.dizi is None:
            return
        im = Image.fromarray(self.dizi)
        # buyuk fotolar ekrandan tasmasin, kaydetme orijinal boyutta kalir
        im.thumbnail((640, 400))
        self.tk_resim = ImageTk.PhotoImage(im)
        self.resim_etiketi.configure(image=self.tk_resim, text="", width=0, height=0)

    def uygula(self, fn, bilgi="Filtre uygulandı"):
        if self.dizi is None:
            self.durum.configure(text="Önce bir fotoğraf aç.")
            return
        self._gecmise_kaydet()
        self.dizi = fn(self.dizi)
        self.taban = self.dizi.copy()
        self._kaydirici_sifirla()
        self.goster()
        h, w = self.dizi.shape[:2]
        self.durum.configure(text=f"{bilgi} · {w}x{h} piksel")

    def histogram_goster(self):
        if self.dizi is None:
            self.durum.configure(text="Önce bir fotoğraf aç.")
            return

        r_h, g_h, b_h, l_h = F.histogram_hesapla(self.dizi)

        pencere = tk.Toplevel(self.kok)
        pencere.title("RGB ve Gri Histogram")
        pencere.configure(bg=ARKA, padx=12, pady=10)

        w, h = 512, 220
        canvas = tk.Canvas(pencere, width=w, height=h, bg=GIRIS_BG, highlightthickness=0)
        canvas.pack()

        en_yuksek = max(1, int(max(r_h.max(), g_h.max(), b_h.max(), l_h.max())))
        kanallar = [
            (l_h, "#9fb3aa"),
            (r_h, "#e05a5a"),
            (g_h, "#52c47e"),
            (b_h, "#5c9ce6"),
        ]

        for kanal, renk in kanallar:
            noktalar = []
            for i in range(256):
                x = i * 2
                y = h - 10 - (int(kanal[i]) / en_yuksek) * (h - 20)
                noktalar.extend([x, y])
            canvas.create_line(*noktalar, fill=renk, width=1.5)

        tk.Label(
            pencere,
            text="Gri (açık) · Kırmızı · Yeşil · Mavi  |  Sol: Koyu (0) - Sağ: Açık (255)",
            bg=ARKA,
            fg=SOLUK,
            pady=6,
        ).pack()

    def damgala(self):
        metin = self.damga_metni.get()
        self.uygula(lambda d: F.damga(d, metin), "Damga eklendi")

    def kaydir(self, deger):
        if self._sessiz_kaydir or self.taban is None:
            return
        self.dizi = F.parlaklik(self.taban, int(deger))
        self.goster()

    def geri_al(self):
        if not self.gecmis:
            self.durum.configure(text="Geri alınacak işlem yok.")
            return
        onceki = self.gecmis.pop()
        self.taban = onceki.copy()
        self.dizi = onceki.copy()
        self._geri_butonunu_guncelle()
        self._kaydirici_sifirla()
        self.goster()
        h, w = self.dizi.shape[:2]
        self.durum.configure(text=f"Son işlem geri alındı · {w}x{h} piksel")

    def sifirla(self):
        if self.orijinal is None:
            return
        self._gecmise_kaydet()
        self.taban = self.orijinal.copy()
        self.dizi = self.orijinal.copy()
        self._kaydirici_sifirla()
        self.goster()
        h, w = self.dizi.shape[:2]
        self.durum.configure(text=f"Orijinale dönüldü · {w}x{h} piksel")

    def ac(self):
        yol = filedialog.askopenfilename(
            filetypes=[("Görseller", "*.png *.jpg *.jpeg *.bmp *.webp"), ("Tüm Dosyalar", "*.*")]
        )
        if not yol:
            return
        try:
            self._dosyadan_yukle(yol)
        except Exception as hata:
            self.durum.configure(text=f"Dosya açılamadı: {hata}")

    def kaydet(self):
        if self.dizi is None:
            self.durum.configure(text="Kaydedilecek fotoğraf yok.")
            return
        yol = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("Tüm Dosyalar", "*.*")],
        )
        if not yol:
            return
        try:
            F.kaydet(self.dizi, yol)
            self.durum.configure(text=f"Kaydedildi: {os.path.basename(yol)}")
        except Exception as hata:
            self.durum.configure(text=f"Kaydedilemedi: {hata}")


def calistir():
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()