"""
Mini Otel Rezervasyon Sistemi - Ana Giriş Ekranı
Tüm modülleri (Müşteri Paneli ve Yönetici Paneli) tek merkezden başlatır.
"""

import tkinter as tk

import tema
import ui_helpers
from models import OtelSistemi
from admin_panel import YoneticiGirisEkrani

from musteri_paneli import MusteriPaneli


class AnaGirisEkrani(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Zeus Otel")
        self.geometry("760x440")
        self.resizable(False, False)
        tema.uygula(self)

        try:
            self.sistem = OtelSistemi()
        except (ValueError, KeyError, TypeError) as err:
            ui_helpers.hata_goster(f"Veriler yüklenemedi: {err}")
            self.destroy()
            return
        self._arayuz_olustur()

    def _arayuz_olustur(self):
        sol = tk.Canvas(self, width=310, height=440, bg=tema.LACIVERT, highlightthickness=0)
        sol.pack(side="left", fill="y")
        sol.create_polygon(
            66, 92, 40, 150, 60, 150, 48, 196, 94, 130, 72, 130, 88, 92,
            fill="#7db4ff", outline="",
        )
        sol.create_text(38, 250, text="Zeus Otel", anchor="w", fill="white", font=(tema.BASLIK_FONTU, 34))
        sol.create_text(40, 298, text="Rezervasyon sistemi", anchor="w", fill="#b9c8e0", font=(tema.FONT, 12))

        sag = tk.Frame(self, bg=tema.ZEMIN, padx=40)
        sag.pack(side="left", fill="both", expand=True)
        icerik = tk.Frame(sag, bg=tema.ZEMIN)
        icerik.place(relx=0, rely=0.5, relwidth=1, anchor="w")

        tk.Label(icerik, text="Hoş geldiniz", bg=tema.ZEMIN, fg=tema.METIN,
                 font=(tema.FONT, 20)).pack(anchor="w", pady=(0, 18))
        self._secim_karti(icerik, "Müşteri Paneli", "Oda arayın, rezervasyon yapın veya iptal edin",
                          self._musteri_panelini_ac).focus_set()
        self._secim_karti(icerik, "Yönetici Girişi", "Odaları ve rezervasyonları yönetin",
                          self._yonetici_girisi_ac)

    def _secim_karti(self, ust, baslik, aciklama, komut):
        kart = tk.Frame(ust, bg=tema.KART, padx=20, pady=16, cursor="hand2", takefocus=1,
                        highlightthickness=2, highlightbackground=tema.CIZGI, highlightcolor=tema.MAVI)
        kart.pack(fill="x", pady=7)
        yazilar = (
            tk.Label(kart, text=baslik, bg=tema.KART, fg=tema.LACIVERT, font=(tema.FONT, 14)),
            tk.Label(kart, text=aciklama, bg=tema.KART, fg=tema.SOLUK, font=(tema.FONT, 10)),
        )
        for yazi in yazilar:
            yazi.pack(anchor="w")

        def boya(renk):
            for w in (kart, *yazilar):
                w.configure(bg=renk)

        kart.bind("<Enter>", lambda _e: boya("#e2edff"))
        kart.bind("<Leave>", lambda _e: boya(tema.KART))
        for w in (kart, *yazilar):
            w.bind("<Button-1>", lambda _e: komut())
        for tus in ("<Return>", "<KP_Enter>", "<space>"):
            kart.bind(tus, lambda _e: komut())
        return kart

    def _musteri_panelini_ac(self):
        try:
            self.sistem.verileri_yukle()
            MusteriPaneli(self, self.sistem)
        except ValueError as err:
            ui_helpers.hata_goster(str(err))

    def _yonetici_girisi_ac(self):
        try:
            self.sistem.verileri_yukle()
            YoneticiGirisEkrani(self, self.sistem)
        except ValueError as err:
            ui_helpers.hata_goster(str(err))


if __name__ == "__main__":
    uygulama = AnaGirisEkrani()
    uygulama.mainloop()
