import uuid
import storage
import validators
from ek_islevler import musteri_bilgisi_dogrula
from tarih_islemleri import tarih_dogrula
from oda_uygunlugu import IPTAL_DURUMLARI, tarih_cakisiyor_mu, uygun_odalari_bul


class RezervasyonYoneticisi:
    IPTAL_DURUMLARI = IPTAL_DURUMLARI

    def __init__(self, odalar=None, rezervasyonlar=None):
        if odalar is None or rezervasyonlar is None:
            yuklenen_odalar, yuklenen_rez = storage.verileri_baslat()
            self.odalar = yuklenen_odalar if odalar is None else odalar
            self.rezervasyonlar = yuklenen_rez if rezervasyonlar is None else rezervasyonlar
        else:
            self.odalar = odalar
            self.rezervasyonlar = rezervasyonlar

    def _kaydet(self, kaydet_callback=None):
        if kaydet_callback:
            kaydet_callback()
        else:
            storage.rezervasyonlari_kaydet(self.rezervasyonlar)

    @staticmethod
    def tarih_dogrula(giris_str, cikis_str):
        return tarih_dogrula(giris_str, cikis_str)

    def tarih_cakisiyor_mu(self, oda_no, yeni_giris, yeni_cikis):
        return tarih_cakisiyor_mu(self.rezervasyonlar, oda_no, yeni_giris, yeni_cikis)

    def uygun_odalari_bul(self, giris_str, cikis_str, kisi_sayisi):
        return uygun_odalari_bul(self.odalar, self.rezervasyonlar, giris_str, cikis_str, kisi_sayisi)

    def benzersiz_rez_no_uret(self):
        """Örn: REZ-8F3A1B formatında benzersiz kod üretir."""
        mevcut_kodlar = {r["rez_no"] for r in self.rezervasyonlar}
        while True:
            yeni_kod = f"REZ-{uuid.uuid4().hex[:6].upper()}"
            if yeni_kod not in mevcut_kodlar:
                return yeni_kod

    def rezervasyon_olustur(self, ad, soyad, telefon, oda_no, giris_str, cikis_str, kisi_sayisi, kaydet_callback=None):
        """Tüm kontrolleri yapar, rezervasyonu oluşturur ve dosyaya kaydeder."""
        if not str(ad).strip() or not str(soyad).strip() or not str(telefon).strip():
            raise ValueError("Ad, soyad ve telefon alanları boş bırakılamaz.")

        giris, cikis, gece_sayisi = self.tarih_dogrula(giris_str, cikis_str)
        musteri_bilgisi_dogrula(ad, soyad, telefon)
        ok, kisi_sayisi = validators.pozitif_tam_sayi_dogrula(kisi_sayisi, "Kişi sayısı")
        if not ok:
            raise ValueError(kisi_sayisi)

        secilen_oda = next((o for o in self.odalar if str(o["oda_no"]).strip() == str(oda_no).strip()), None)
        if not secilen_oda:
            raise ValueError("Seçilen oda sistemde bulunamadı.")
        if secilen_oda.get("durum", "Aktif") != "Aktif":
            raise ValueError("Seçilen oda şu anda bakımda olduğu için rezervasyon yapılamaz.")
        if kisi_sayisi > int(secilen_oda["kapasite"]):
            raise ValueError(f"Bu oda en fazla {secilen_oda['kapasite']} kişiliktir.")
        if self.tarih_cakisiyor_mu(secilen_oda["oda_no"], giris, cikis):
            raise ValueError("Seçilen oda bu tarihler arasında doludur.")

        toplam_tutar = round(gece_sayisi * float(secilen_oda["gecelik_fiyat"]), 2)
        rez_no = self.benzersiz_rez_no_uret()
        oda_tipi = secilen_oda.get("tip") or secilen_oda.get("oda_tipi", "")

        yeni_rezervasyon = {
            "rez_no": rez_no,
            "ad": ad.strip(),
            "soyad": soyad.strip(),
            "telefon": str(telefon).strip(),
            "oda_no": str(secilen_oda["oda_no"]).strip(),
            "oda_tipi": oda_tipi,
            "giris_tarihi": giris.strftime("%Y-%m-%d"),
            "cikis_tarihi": cikis.strftime("%Y-%m-%d"),
            "kisi_sayisi": kisi_sayisi,
            "gece_sayisi": gece_sayisi,
            "gecelik_fiyat": float(secilen_oda["gecelik_fiyat"]),
            "toplam_tutar": toplam_tutar,
            "durum": "Aktif",
        }

        self.rezervasyonlar.append(yeni_rezervasyon)
        try:
            self._kaydet(kaydet_callback)
        except ValueError:
            self.rezervasyonlar.remove(yeni_rezervasyon)
            raise
        return yeni_rezervasyon

    def rezervasyon_sorgula(self, rez_no):
        """Rezervasyon numarasına göre kaydı bulur."""
        aranan = str(rez_no).strip().upper()
        for rez in self.rezervasyonlar:
            if str(rez.get("rez_no", "")).upper() == aranan:
                return rez
        raise ValueError("Girilen numaraya ait rezervasyon bulunamadı.")

    def rezervasyon_iptal_et(self, rez_no, kaydet_callback=None):
        """Aktif rezervasyonu iptal eder ve odayı tekrar müsait hale getirir."""
        rez = self.rezervasyon_sorgula(rez_no)
        if rez.get("durum") in self.IPTAL_DURUMLARI:
            raise ValueError("Bu rezervasyon zaten iptal edilmiş.")
        if rez.get("durum") == "Tamamlandı":
            raise ValueError("Tamamlanmış rezervasyon iptal edilemez.")
        eski_durum = rez["durum"]
        rez["durum"] = "İptal Edildi"
        try:
            self._kaydet(kaydet_callback)
        except ValueError:
            rez["durum"] = eski_durum
            raise
        return rez
