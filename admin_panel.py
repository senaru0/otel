import os
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date

import storage
import tema
import ui_helpers
from ek_islevler import gunluk_musteriler, musteri_satirlari, rezervasyon_detayi
from models import OtelSistemi, TARIH_FORMATI


class YoneticiGirisEkrani(tk.Toplevel):
    """Yönetici kullanıcı adı ve şifre doğrulama penceresi."""

    def __init__(self, master, sistem, basarili_callback=None):
        super().__init__(master)
        self.sistem = sistem
        self.basarili_callback = basarili_callback

        self.title("Yönetici Girişi")
        self.geometry("420x270")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        cerceve = ttk.Frame(self, padding=20)
        cerceve.pack(fill="both", expand=True)

        ttk.Label(cerceve, text="Yönetici Girişi", font=(tema.FONT, 13, "bold")).pack(pady=(0, 12))

        form = ttk.Frame(cerceve)
        form.pack(fill="x")
        ttk.Label(form, text="Kullanıcı Adı:").grid(row=0, column=0, sticky="w", pady=5)
        self.ent_kullanici = ttk.Entry(form, width=22)
        self.ent_kullanici.grid(row=0, column=1, pady=5, padx=(8, 0))
        self.ent_kullanici.focus()

        ttk.Label(form, text="Şifre:").grid(row=1, column=0, sticky="w", pady=5)
        self.ent_sifre = ttk.Entry(form, width=22, show="*")
        self.ent_sifre.grid(row=1, column=1, pady=5, padx=(8, 0))

        butonlar = ttk.Frame(cerceve)
        butonlar.pack(fill="x", pady=(14, 0))
        ttk.Button(butonlar, text="Giriş Yap", style="Ana.TButton", command=self._giris_yap).pack(side="right", padx=(6, 0))
        ttk.Button(butonlar, text="İptal", command=self.destroy).pack(side="right")

        self.bind("<Return>", lambda _e: self._giris_yap())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _giris_yap(self):
        ok, mesaj = self.sistem.yonetici_giris(self.ent_kullanici.get(), self.ent_sifre.get())
        if ok:
            self.destroy()
            if self.basarili_callback:
                self.basarili_callback()
            else:
                YoneticiPaneli(self.master, self.sistem)
        else:
            ui_helpers.hata_goster(mesaj, "Hatalı Giriş")
            self.ent_sifre.delete(0, tk.END)


class YoneticiPaneli(tk.Toplevel):
    """Yönetici Dashboard: İstatistikler, Oda Yönetimi, Rezervasyon Yönetimi, Müşteri Listesi."""

    def __init__(self, master, sistem):
        super().__init__(master)
        self.sistem = sistem
        if not sistem.aktif_yonetici:
            self.destroy()
            ui_helpers.hata_goster("Önce yönetici girişi yapın.")
            return
        self.transient(master)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.title(f"Yönetici Paneli - {sistem.aktif_yonetici or 'Admin'}")
        self.geometry("980x620")
        self.minsize(860, 540)

        ust = ttk.Frame(self, padding=(12, 8))
        ust.pack(fill="x")
        ttk.Label(ust, text="Zeus Otel Yönetim Paneli", font=(tema.FONT, 12, "bold")).pack(side="left")
        ttk.Button(ust, text="Çıkış", command=self.destroy).pack(side="right")
        ttk.Button(ust, text="Yenile", command=self._tumunu_yenile).pack(side="right", padx=(0, 8))

        tema.baslik_yap(ust)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        self.tab_stat = ttk.Frame(notebook, padding=10, style="Zemin.TFrame")
        self.tab_oda = ttk.Frame(notebook, padding=10, style="Zemin.TFrame")
        self.tab_rez = ttk.Frame(notebook, padding=10, style="Zemin.TFrame")
        self.tab_mus = ttk.Frame(notebook, padding=10, style="Zemin.TFrame")

        notebook.add(self.tab_stat, text="İstatistik & Doluluk")
        notebook.add(self.tab_oda, text="Oda Yönetimi")
        notebook.add(self.tab_rez, text="Rezervasyon Yönetimi")
        notebook.add(self.tab_mus, text="Müşteri Listesi")

        self._stat_sekmesi_kur()
        self._oda_sekmesi_kur()
        self._rez_sekmesi_kur()
        self._mus_sekmesi_kur()
        self._tumunu_yenile()
        self.grab_set()

    def destroy(self):
        self.sistem.aktif_yonetici = None
        super().destroy()

    def _tumunu_yenile(self):
        try:
            self.sistem.verileri_yukle()
        except ValueError as err:
            ui_helpers.hata_goster(str(err))
            return
        self._stat_guncelle()
        self._odalari_listele()
        self._rez_listele()
        self._mus_listele()

    # --- 1. İSTATİSTİK & DOLULUK ---
    def _stat_sekmesi_kur(self):
        ust = ttk.Frame(self.tab_stat)
        ust.pack(fill="x", pady=(0, 10))
        ttk.Label(ust, text="Tarih (YYYY-AA-GG):").pack(side="left")
        self.ent_stat_tarih = ttk.Entry(ust, width=14)
        self.ent_stat_tarih.insert(0, date.today().strftime(TARIH_FORMATI))
        self.ent_stat_tarih.pack(side="left", padx=6)
        self.ent_stat_tarih.bind("<Return>", lambda _e: self._stat_guncelle())
        ttk.Button(ust, text="Hesapla", style="Ana.TButton", command=self._stat_guncelle).pack(side="left")

        ozet = ttk.LabelFrame(self.tab_stat, text="Özet Bilgiler", padding=10)
        ozet.pack(fill="x", pady=(0, 10))
        self.ozet_kutulari = tema.OzetKutulari(ozet, ("Toplam oda", "Dolu", "Boş", "Doluluk oranı"))
        self.ozet_kutulari.pack(fill="x")
        self.lbl_stat_gelir = ttk.Label(ozet, text="", font=(tema.FONT, 10), wraplength=780)
        self.lbl_stat_gelir.pack(anchor="w", pady=(4, 0))

        self.tree_stat = ui_helpers.tablo_olustur(
            self.tab_stat,
            sutunlar=("oda_no", "tip", "kapasite", "fiyat", "durum", "musteri"),
            basliklar=("Oda No", "Oda Tipi", "Kapasite", "Gecelik Fiyat (TL)", "Seçili Tarih Durumu", "Konaklayan Müşteri"),
            genislikler=(80, 145, 80, 140, 145, 180),
        )

    def _stat_guncelle(self):
        try:
            veri = self.sistem.istatistikleri_hesapla(self.ent_stat_tarih.get())
        except ValueError:
            ui_helpers.hata_goster("Tarihi YYYY-AA-GG formatında girin (ör. 2026-12-13).")
            return

        self.ozet_kutulari.guncelle(
            (veri["toplam_oda"], veri["dolu_oda"], veri["bos_oda"], f"%{veri['doluluk_orani']}")
        )
        self.lbl_stat_gelir.config(
            text=(
                f"Toplam Rezervasyon: {veri['toplam_rez']}   |   Müşteri: {veri['toplam_musteri']}   |   "
                f"Aktif Rezervasyon: {veri['aktif_rez']}   |   "
                f"İptal Rezervasyon: {veri['iptal_rez']}   |   "
                f"Toplam Gelir (İptaller Hariç): {veri['toplam_gelir']:,.2f} TL"
            )
        )
        satirlar = [
            (o.oda_no, o.tip, o.kapasite, f"{o.gecelik_fiyat:.2f}", durum, gunluk_musteriler(self.sistem, veri["tarih"], o.oda_no))
            for o, durum in veri["oda_durumlari"]
        ]
        ui_helpers.tablo_doldur(self.tree_stat, satirlar)

    # --- 2. ODA YÖNETİMİ ---
    def _oda_sekmesi_kur(self):
        form = ttk.LabelFrame(self.tab_oda, text="Oda Ekle / Güncelle / Sil", padding=10)
        form.pack(fill="x", pady=(0, 10))

        ttk.Label(form, text="Oda No:").grid(row=0, column=0, padx=4)
        self.ent_oda_no = ttk.Entry(form, width=10)
        self.ent_oda_no.grid(row=0, column=1, padx=4)

        ttk.Label(form, text="Tip:").grid(row=0, column=2, padx=4)
        self.cmb_oda_tip = ttk.Combobox(
            form, values=["Tek Kişilik", "Çift Kişilik", "Aile Odası", "Suit Oda"], width=14, state="readonly"
        )
        self.cmb_oda_tip.set("Tek Kişilik")
        self.cmb_oda_tip.grid(row=0, column=3, padx=4)

        ttk.Label(form, text="Kapasite:").grid(row=0, column=4, padx=4)
        self.ent_oda_kap = ttk.Entry(form, width=6)
        self.ent_oda_kap.grid(row=0, column=5, padx=4)

        ttk.Label(form, text="Fiyat:").grid(row=0, column=6, padx=4)
        self.ent_oda_fiyat = ttk.Entry(form, width=10)
        self.ent_oda_fiyat.grid(row=0, column=7, padx=4)

        ttk.Label(form, text="Durum:").grid(row=0, column=8, padx=4)
        self.cmb_oda_durum = ttk.Combobox(form, values=["Aktif", "Bakımda"], width=10, state="readonly")
        self.cmb_oda_durum.set("Aktif")
        self.cmb_oda_durum.grid(row=0, column=9, padx=4)

        self.foto_yolu = ""
        ttk.Label(form, text="Fotoğraf (PNG):").grid(row=0, column=10, padx=4)
        self.btn_foto = ttk.Button(form, text="Fotoğraf seç", command=self._foto_sec)
        self.btn_foto.grid(row=0, column=11, padx=4)

        btns = ttk.Frame(form)
        btns.grid(row=1, column=0, columnspan=10, sticky="e", pady=(8, 0))
        ttk.Button(btns, text="Ekle", style="Ana.TButton", command=self._oda_ekle).pack(side="left", padx=4)
        ttk.Button(btns, text="Güncelle", style="Ana.TButton", command=self._oda_guncelle).pack(side="left", padx=4)
        ttk.Button(btns, text="Sil", style="Tehlike.TButton", command=self._oda_sil).pack(side="left", padx=4)

        tema.akisli(form, 140)

        self.tree_odalar = ui_helpers.tablo_olustur(
            self.tab_oda,
            sutunlar=("oda_no", "tip", "kapasite", "fiyat", "durum"),
            basliklar=("Oda No", "Oda Tipi", "Kapasite", "Gecelik Fiyat (TL)", "Durum"),
            genislikler=(100, 180, 100, 150, 120),
        )
        self.tree_odalar.bind("<<TreeviewSelect>>", self._oda_secildi)

    def _foto_sec(self):
        yol = filedialog.askopenfilename(parent=self, title="Oda fotoğrafı seç", filetypes=[("PNG görseli", "*.png")])
        if not yol:
            return
        try:
            tk.PhotoImage(master=self, file=yol)
        except tk.TclError:
            ui_helpers.hata_goster("Dosya açılamadı. Geçerli bir PNG görseli seçin.")
            return
        self.foto_yolu = yol
        ad = os.path.basename(yol)
        self.btn_foto.config(text=ad if len(ad) <= 18 else ad[:15] + "...")

    def _foto_temizle(self):
        self.foto_yolu = ""
        self.btn_foto.config(text="Fotoğraf seç")

    def _foto_kaydet(self, oda_no):
        if not self.foto_yolu:
            return
        klasor = os.path.join(storage.KLASOR, "gorseller")
        hedef = os.path.join(klasor, f"{oda_no}.png")
        try:
            if os.path.basename(oda_no) != oda_no:
                raise OSError
            os.makedirs(klasor, exist_ok=True)
            if not (os.path.exists(hedef) and os.path.samefile(self.foto_yolu, hedef)):
                shutil.copyfile(self.foto_yolu, hedef)
        except OSError:
            ui_helpers.uyari_goster("Oda kaydedildi ancak fotoğraf kopyalanamadı.")
        self._foto_temizle()

    def _odalari_listele(self):
        satirlar = [
            (o.oda_no, o.tip, o.kapasite, f"{o.gecelik_fiyat:.2f}", o.durum)
            for o in sorted(self.sistem.odalar, key=lambda x: x.oda_no)
        ]
        ui_helpers.tablo_doldur(self.tree_odalar, satirlar)

    def _oda_secildi(self, _e):
        secili = self.tree_odalar.selection()
        if not secili:
            return
        v = self.tree_odalar.item(secili[0], "values")
        self._foto_temizle()
        self.ent_oda_no.delete(0, tk.END)
        self.ent_oda_no.insert(0, v[0])
        self.cmb_oda_tip.set(v[1])
        self.ent_oda_kap.delete(0, tk.END)
        self.ent_oda_kap.insert(0, v[2])
        self.ent_oda_fiyat.delete(0, tk.END)
        self.ent_oda_fiyat.insert(0, v[3])
        self.cmb_oda_durum.set(v[4])

    def _oda_ekle(self):
        try:
            oda = self.sistem.oda_ekle(
                self.ent_oda_no.get(),
                self.cmb_oda_tip.get(),
                self.ent_oda_kap.get(),
                self.ent_oda_fiyat.get(),
                self.cmb_oda_durum.get(),
            )
            self._foto_kaydet(oda.oda_no)
            ui_helpers.bilgi_goster("Yeni oda eklendi.")
            self._tumunu_yenile()
        except ValueError as err:
            ui_helpers.hata_goster(str(err))

    def _oda_guncelle(self):
        try:
            oda = self.sistem.oda_guncelle(
                self.ent_oda_no.get(),
                self.cmb_oda_tip.get(),
                self.ent_oda_kap.get(),
                self.ent_oda_fiyat.get(),
                self.cmb_oda_durum.get(),
            )
            self._foto_kaydet(oda.oda_no)
            ui_helpers.bilgi_goster("Oda güncellendi.")
            self._tumunu_yenile()
        except ValueError as err:
            ui_helpers.hata_goster(str(err))

    def _oda_sil(self):
        oda_no = self.ent_oda_no.get().strip()
        if not oda_no:
            ui_helpers.uyari_goster("Lütfen silmek için bir oda seçin.")
            return
        if not messagebox.askyesno("Onay", f"Oda {oda_no} silinsin mi?", parent=self):
            return
        try:
            self.sistem.oda_sil(oda_no)
            ui_helpers.bilgi_goster(f"Oda {oda_no} silindi.")
            self._tumunu_yenile()
        except ValueError as err:
            ui_helpers.hata_goster(str(err), "Silme Engellendi")

    # --- 3. REZERVASYON YÖNETİMİ ---
    def _rez_sekmesi_kur(self):
        ust = ttk.Frame(self.tab_rez)
        ust.pack(fill="x", pady=(0, 8))
        ttk.Label(ust, text="Ara:").pack(side="left")
        self.ent_rez_ara = ttk.Entry(ust, width=22)
        self.ent_rez_ara.pack(side="left", padx=6)
        self.ent_rez_ara.bind("<Return>", lambda _e: self._rez_listele())
        self.cmb_rez_durum = ttk.Combobox(ust, values=["Tümü", "Aktif", "İptal", "Tamamlandı"], width=10, state="readonly")
        self.cmb_rez_durum.set("Tümü")
        self.cmb_rez_durum.pack(side="left", padx=4)
        ttk.Button(ust, text="Filtrele", style="Ana.TButton", command=self._rez_listele).pack(side="left", padx=4)
        ttk.Button(ust, text="Detay", command=self._rez_detay).pack(side="left", padx=4)

        duzen = ttk.LabelFrame(self.tab_rez, text="Seçili Rezervasyonu Güncelle / İptal Et", padding=8)
        duzen.pack(fill="x", pady=(0, 8))

        ttk.Label(duzen, text="Rez No:").grid(row=0, column=0, padx=4)
        self.ent_rez_no = ttk.Entry(duzen, width=12, state="readonly")
        self.ent_rez_no.grid(row=0, column=1, padx=4)

        ttk.Label(duzen, text="Oda:").grid(row=0, column=2, padx=4)
        self.ent_rez_oda = ttk.Entry(duzen, width=8)
        self.ent_rez_oda.grid(row=0, column=3, padx=4)

        ttk.Label(duzen, text="Giriş:").grid(row=0, column=4, padx=4)
        self.ent_rez_giris = ttk.Entry(duzen, width=12)
        self.ent_rez_giris.grid(row=0, column=5, padx=4)

        ttk.Label(duzen, text="Çıkış:").grid(row=0, column=6, padx=4)
        self.ent_rez_cikis = ttk.Entry(duzen, width=12)
        self.ent_rez_cikis.grid(row=0, column=7, padx=4)

        ttk.Label(duzen, text="Kişi:").grid(row=0, column=8, padx=4)
        self.ent_rez_kisi = ttk.Entry(duzen, width=5)
        self.ent_rez_kisi.grid(row=0, column=9, padx=4)

        ttk.Button(duzen, text="Güncelle", style="Ana.TButton", command=self._rez_guncelle).grid(row=0, column=10, padx=4)
        ttk.Button(duzen, text="İptal Et", style="Tehlike.TButton", command=self._rez_iptal).grid(row=0, column=11, padx=4)

        tema.akisli(duzen, 120)

        self.tree_rez = ui_helpers.tablo_olustur(
            self.tab_rez,
            sutunlar=("rez_no", "oda_no", "musteri", "giris", "cikis", "kisi", "tutar", "durum"),
            basliklar=("Rez No", "Oda", "Müşteri", "Giriş", "Çıkış", "Kişi", "Toplam (TL)", "Durum"),
            genislikler=(95, 70, 160, 100, 100, 55, 105, 80),
        )
        self.tree_rez.bind("<<TreeviewSelect>>", self._rez_secildi)

    def _rez_detay(self):
        secili = self.tree_rez.selection()
        if not secili:
            ui_helpers.uyari_goster("Lütfen bir rezervasyon seçin.")
            return
        rez = self.sistem.rezervasyon_bul(self.tree_rez.item(secili[0], "values")[0])
        if rez:
            ui_helpers.bilgi_goster(rezervasyon_detayi(rez), "Rezervasyon Detayı")

    def _rez_listele(self):
        sonuc = self.sistem.rezervasyon_ara(self.ent_rez_ara.get(), self.cmb_rez_durum.get())
        satirlar = [
            (r.rez_no, r.oda_no, r.musteri_ad_soyad, r.giris_tarihi, r.cikis_tarihi, r.kisi_sayisi, f"{r.toplam_tutar:.2f}", r.durum)
            for r in sonuc
        ]
        ui_helpers.tablo_doldur(self.tree_rez, satirlar)

    def _rez_secildi(self, _e):
        secili = self.tree_rez.selection()
        if not secili:
            return
        v = self.tree_rez.item(secili[0], "values")
        self.ent_rez_no.config(state="normal")
        self.ent_rez_no.delete(0, tk.END)
        self.ent_rez_no.insert(0, v[0])
        self.ent_rez_no.config(state="readonly")
        for ent, val in [(self.ent_rez_oda, v[1]), (self.ent_rez_giris, v[3]), (self.ent_rez_cikis, v[4]), (self.ent_rez_kisi, v[5])]:
            ent.delete(0, tk.END)
            ent.insert(0, val)

    def _rez_guncelle(self):
        rez_no = self.ent_rez_no.get().strip()
        if not rez_no:
            ui_helpers.uyari_goster("Lütfen listeden bir rezervasyon seçin.")
            return
        try:
            self.sistem.rezervasyon_guncelle(
                rez_no, self.ent_rez_oda.get(), self.ent_rez_giris.get(), self.ent_rez_cikis.get(), self.ent_rez_kisi.get()
            )
            ui_helpers.bilgi_goster("Rezervasyon güncellendi.")
            self._tumunu_yenile()
        except ValueError as err:
            ui_helpers.hata_goster(str(err), "Güncelleme Hatası")

    def _rez_iptal(self):
        rez_no = self.ent_rez_no.get().strip()
        if not rez_no:
            ui_helpers.uyari_goster("Lütfen listeden bir rezervasyon seçin.")
            return
        if not messagebox.askyesno("Onay", f"{rez_no} iptal edilsin mi?", parent=self):
            return
        try:
            self.sistem.rezervasyon_iptal(rez_no)
            ui_helpers.bilgi_goster(f"{rez_no} iptal edildi.")
            self._tumunu_yenile()
        except ValueError as err:
            ui_helpers.hata_goster(str(err))

    # --- 4. MÜŞTERİ LİSTESİ ---
    def _mus_sekmesi_kur(self):
        ust = ttk.Frame(self.tab_mus)
        ust.pack(fill="x", pady=(0, 8))
        ttk.Label(ust, text="Müşteri Ara:").pack(side="left")
        self.ent_mus_ara = ttk.Entry(ust, width=28)
        self.ent_mus_ara.pack(side="left", padx=6)
        self.ent_mus_ara.bind("<Return>", lambda _e: self._mus_listele())
        ttk.Button(ust, text="Ara", style="Ana.TButton", command=self._mus_listele).pack(side="left")

        self.tree_mus = ui_helpers.tablo_olustur(
            self.tab_mus,
            sutunlar=("ad", "soyad", "telefon", "rez_no", "oda_no", "giris", "cikis"),
            basliklar=("Ad", "Soyad", "Telefon", "Rez No", "Oda No", "Giriş", "Çıkış"),
            genislikler=(110, 110, 130, 110, 75, 110, 110),
        )

    def _mus_listele(self):
        satirlar = musteri_satirlari(self.sistem, self.ent_mus_ara.get())
        ui_helpers.tablo_doldur(self.tree_mus, satirlar)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Mini Otel Sistemi - Yönetici Testi")
    root.geometry("360x170")
    tema.uygula(root)
    otel = OtelSistemi()
    ttk.Label(root, text="Yönetici Girişi: admin / 1234", font=(tema.FONT, 10)).pack(pady=20)
    ttk.Button(root, text="Yönetici Panelini Aç", command=lambda: YoneticiGirisEkrani(root, otel)).pack()
    root.mainloop()
