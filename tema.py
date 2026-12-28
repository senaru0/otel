import os
import tkinter as tk
from tkinter import ttk, font

import storage

FONT, BASLIK_FONTU = "Bahnschrift", "Palatino Linotype"
LACIVERT, MAVI, ZEMIN, KART = "#14253d", "#1d5fd1", "#eef3f9", "#ffffff"
METIN, SOLUK, CIZGI, KIRMIZI = "#172033", "#52607a", "#cbd5e3", "#b42318"


def uygula(kok):
    for ad in ("TkDefaultFont", "TkTextFont", "TkHeadingFont"):
        font.nametofont(ad).configure(family=FONT, size=10)
    kok.configure(bg=ZEMIN)
    kok.option_add("*Toplevel.background", ZEMIN)
    s = ttk.Style(kok)
    s.theme_use("clam")
    s.configure(".", background=KART, foreground=METIN, bordercolor=CIZGI,
                lightcolor=KART, darkcolor=KART, focuscolor=LACIVERT)
    s.configure("Zemin.TFrame", background=ZEMIN)
    s.configure("Baslik.TFrame", background=LACIVERT)
    s.configure("Baslik.TLabel", background=LACIVERT, foreground=KART)
    s.configure("TLabelframe", padding=10, relief="solid", borderwidth=1)
    s.configure("TLabelframe.Label", foreground=LACIVERT, font=(FONT, 10, "bold"))
    for stil, renk, yazi, ustunde in (
        ("TButton", "#e3eaf4", LACIVERT, "#d2ddee"),
        ("Ana.TButton", MAVI, KART, "#174ca8"),
        ("Tehlike.TButton", "#fdecea", KIRMIZI, "#f9d5d1"),
        ("Baslik.TButton", "#2b405f", KART, "#3b5377"),
    ):
        s.configure(stil, background=renk, foreground=yazi, padding=(14, 7), borderwidth=1, bordercolor=renk,
                    relief="flat", lightcolor=renk, darkcolor=renk)
        s.map(stil, background=[("active", ustunde)], relief=[("pressed", "flat")],
              lightcolor=[("active", ustunde)], darkcolor=[("active", ustunde)], bordercolor=[("focus", "#6ea8ff")])
    for stil in ("TEntry", "TCombobox"):
        s.configure(stil, padding=5, fieldbackground=KART)
        s.map(stil, bordercolor=[("focus", MAVI)], lightcolor=[("focus", MAVI)])
    s.map("TCombobox", fieldbackground=[("readonly", KART)])
    s.map("TEntry", fieldbackground=[("readonly", ZEMIN)])
    s.configure("TNotebook", background=ZEMIN, borderwidth=0)
    s.configure("TNotebook.Tab", padding=(16, 7), background="#dbe4f0", foreground=SOLUK)
    s.map("TNotebook.Tab", background=[("selected", KART)], foreground=[("selected", LACIVERT)])
    s.configure("Treeview", rowheight=30, fieldbackground=KART)
    s.map("Treeview", background=[("selected", MAVI)], foreground=[("selected", KART)])
    s.configure("Treeview.Heading", background="#dbe4f0", foreground=LACIVERT, padding=6)
    s.configure("TScrollbar", background=CIZGI, troughcolor=ZEMIN, bordercolor=ZEMIN,
                lightcolor=CIZGI, darkcolor=CIZGI, arrowcolor=SOLUK, relief="flat")
    for tus in ("<Return>", "<KP_Enter>"):
        kok.bind_class("TButton", tus, lambda e: (e.widget.invoke(), "break")[1])


def baslik_yap(cerceve):
    cerceve.configure(style="Baslik.TFrame", padding=(16, 12))
    for w in cerceve.winfo_children():
        w.configure(style="Baslik.TButton" if isinstance(w, ttk.Button) else "Baslik.TLabel")


def akisli(cerceve, en_az=165):
    gruplar = []
    for w in cerceve.winfo_children():
        if gruplar and len(gruplar[-1]) == 1 and isinstance(gruplar[-1][0], ttk.Label):
            gruplar[-1].append(w)
        else:
            gruplar.append([w])
    onceki = [0]

    def diz(e):
        n = max(1, min(len(gruplar), e.width // en_az))
        if n == onceki[0]:
            return
        onceki[0] = n
        for i in range(12):
            cerceve.columnconfigure(i, weight=int(i < n), uniform="a" if i < n else "")
        alanlar = [g for g in gruplar if not isinstance(g[0], ttk.Frame)]
        for i, grup in enumerate(alanlar):
            satir, sutun = divmod(i, n)
            for j, w in enumerate(grup):
                alt = j or not isinstance(w, ttk.Label)
                w.grid(row=satir * 2 + int(bool(alt)), column=sutun, columnspan=1,
                       sticky="ew" if alt else "w", padx=5, pady=2)
        alt_satir = (len(alanlar) + n - 1) // n * 2
        for i, grup in enumerate(g for g in gruplar if isinstance(g[0], ttk.Frame)):
            grup[0].grid(row=alt_satir + i, column=0, columnspan=n, sticky="e", padx=5, pady=(8, 0))

    cerceve.bind("<Configure>", diz)


class OzetKutulari(ttk.Frame):
    def __init__(self, master, basliklar):
        super().__init__(master)
        self.degerler = []
        for i, metin in enumerate(basliklar):
            self.columnconfigure(i, weight=1, uniform="k")
            kutu = tk.Frame(self, bg=ZEMIN, padx=12, pady=8)
            kutu.grid(row=0, column=i, sticky="ew", padx=4)
            deger = tk.Label(kutu, bg=ZEMIN, fg=LACIVERT, font=(FONT, 18, "bold"))
            deger.pack(anchor="w")
            tk.Label(kutu, text=metin, bg=ZEMIN, fg=SOLUK).pack(anchor="w")
            self.degerler.append(deger)

    def guncelle(self, degerler):
        for etiket, deger in zip(self.degerler, degerler):
            etiket.config(text=deger)


class OdaGalerisi(ttk.Frame):
    """Tablodaki satırları kart olarak gösterir; seçim tabloya yazılır."""

    def __init__(self, master, tablo):
        super().__init__(master)
        self.tablo, self.kartlar, self.gorseller, self.boyut = tablo, {}, {}, (1, 230)
        self.alan = tk.Canvas(self, bg=KART, highlightthickness=0, height=200)
        kaydirma = ttk.Scrollbar(self, command=self.alan.yview)
        self.alan.configure(yscrollcommand=kaydirma.set)
        kaydirma.pack(side="right", fill="y")
        self.alan.pack(fill="both", expand=True)
        self.ic = tk.Frame(self.alan, bg=KART)
        pencere = self.alan.create_window(0, 0, window=self.ic, anchor="nw")
        self.ic.bind("<Configure>", lambda e: self.alan.configure(scrollregion=(0, 0, e.width, e.height)))

        def boyutla(e):
            self.alan.itemconfigure(pencere, width=e.width)
            n = max(1, e.width // 230)
            yeni = (n, max(160, (e.width // n - 24) // 10 * 10))
            if yeni != self.boyut:
                self.boyut = yeni
                self.ciz()

        self.alan.bind("<Configure>", boyutla)
        tablo.bind("<<TreeviewSelect>>", lambda _e: self.isaretle(), add="+")
        for olay in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.winfo_toplevel().bind(olay, self._kaydir, add="+")

    def _kaydir(self, e):
        if str(e.widget).startswith(str(self.alan)) and self.ic.winfo_height() > self.alan.winfo_height():
            self.alan.yview_scroll(-1 if e.num == 4 or e.delta > 0 else 1, "units")

    def _gorsel(self, oda_no, en, boy):
        if oda_no not in self.gorseller:
            self.gorseller[oda_no] = None
            for uzanti in ("png", "gif"):
                yol = os.path.join(storage.KLASOR, "gorseller", f"{oda_no}.{uzanti}")
                try:
                    self.gorseller[oda_no] = tk.PhotoImage(master=self, file=yol)
                    break
                except tk.TclError:
                    pass
        resim = self.gorseller[oda_no]
        if resim is None:
            return None
        oran = max(1, -(-resim.width() // en), -(-resim.height() // boy))
        return resim.subsample(oran)

    def ciz(self):
        for w in self.ic.winfo_children():
            w.destroy()
        self.kartlar = {}
        n, en = self.boyut
        boy = en * 10 // 16
        satirlar = self.tablo.get_children()
        if not satirlar:
            tk.Label(self.ic, text="Uygun oda yok. Tarihleri veya kişi sayısını değiştirin.",
                     bg=KART, fg=SOLUK, wraplength=en, pady=30).grid(padx=12)
        for i, iid in enumerate(satirlar):
            no, tip, kisi, fiyat, toplam = (str(v) for v in self.tablo.item(iid, "values"))
            kart = tk.Frame(self.ic, bg=KART, highlightthickness=3, highlightcolor=LACIVERT, takefocus=1)
            kart.grid(row=i // n, column=i % n, padx=6, pady=6, sticky="n")
            foto = tk.Canvas(kart, width=en, height=boy, bg="#dbe4f0", highlightthickness=0)
            foto.pack()
            foto.resim = self._gorsel(no, en, boy)
            if foto.resim:
                foto.create_image(en // 2, boy // 2, image=foto.resim)
            else:
                foto.create_text(en // 2, boy // 2, text=f"Oda {no}\nFotoğraf yok", fill=SOLUK, justify="center")
            yazilar = [(f"Oda {no}, {tip}", METIN), (f"{kisi} kişilik", SOLUK), (f"{fiyat} TL / gece", MAVI)]
            if toplam != "-":
                yazilar.append((f"Toplam: {toplam}", METIN))
            for metin, renk in yazilar:
                tk.Label(kart, text=metin, bg=KART, fg=renk, wraplength=en - 12).pack(anchor="w", padx=6)
            for w in (kart, *kart.winfo_children()):
                w.bind("<Button-1>", lambda _e, i=iid, k=kart: self._sec(i, k))
            for tus in ("<Return>", "<space>"):
                kart.bind(tus, lambda _e, i=iid, k=kart: self._sec(i, k))
            kart.bind("<FocusIn>", lambda _e, k=kart: self._goster(k))
            self.kartlar[iid] = kart
        self.isaretle()

    def _sec(self, iid, kart):
        kart.focus_set()
        self.tablo.selection_set(iid)

    def _goster(self, kart):
        toplam, ust = max(1, self.ic.winfo_height()), kart.winfo_y()
        gorunen_ust = self.alan.canvasy(0)
        if ust < gorunen_ust or ust + kart.winfo_height() > gorunen_ust + self.alan.winfo_height():
            self.alan.yview_moveto(ust / toplam)

    def isaretle(self):
        secili = self.tablo.selection()
        for iid, kart in self.kartlar.items():
            kart.configure(highlightbackground=MAVI if iid in secili else CIZGI)
