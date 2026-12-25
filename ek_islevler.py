"""Eksik olan ortak doğrulama, rezervasyon özeti ve yönetici detay işlemleri."""
from datetime import date, datetime
import re


def tarih_ayristir(tarih):
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(str(tarih).strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError("Tarih formatı YYYY-AA-GG veya GG.AA.YYYY olmalıdır.")


def musteri_bilgisi_dogrula(ad, soyad, telefon):
    for metin in (ad, soyad):
        if not isinstance(metin, str) or not any(c.isalpha() for c in metin) or any(not (c.isalpha() or c in " -'’") for c in metin):
            raise ValueError("Geçerli ad ve soyad girin.")
    telefon = str(telefon).strip()
    if not re.fullmatch(r"\+?[0-9 ()-]+", telefon) or sum(c.isdigit() for c in telefon) != 11:
        raise ValueError("Telefon numarası 11 rakam olmalıdır (ör. 05551234567).")


def rezervasyon_onizleme(yonetici, ad, soyad, telefon, oda_no, giris, cikis, kisi):
    # Kayıt oluşturmadan önce müşteri bilgisi, tarih ve oda uygunluğu kontrol edilir.
    import validators
    musteri_bilgisi_dogrula(ad, soyad, telefon)
    ok, kisi = validators.pozitif_tam_sayi_dogrula(kisi, "Kişi sayısı")
    if not ok:
        raise ValueError(kisi)
    odalar, gece = yonetici.uygun_odalari_bul(giris, cikis, kisi)
    oda = next((o for o in odalar if str(o["oda_no"]) == str(oda_no)), None)
    if oda is None:
        raise ValueError("Seçilen oda uygun değil. Tarihleri, oda durumunu ve kapasiteyi kontrol edin.")
    fiyat = float(oda["gecelik_fiyat"])
    return oda, gece, fiyat, round(gece * fiyat, 2)


def musteri_satirlari(sistem, arama=""):
    # Her rezervasyon ayrı satırdır; numara, oda ve telefonla da aranabilir.
    return [(r.ad, r.soyad, r.telefon, r.rez_no, r.oda_no, r.giris_tarihi, r.cikis_tarihi)
            for r in sistem.rezervasyon_ara(arama)]


def gunluk_musteriler(sistem, tarih, oda_no):
    return ", ".join(r.musteri_ad_soyad for r in sistem.rezervasyonlar
                     if r.oda_no == oda_no and r.secili_tarihte_dolu_mu(tarih)) or "-"


def rezervasyon_detayi(rez):
    return (f"Rezervasyon No: {rez.rez_no}\nMüşteri: {rez.musteri_ad_soyad}\n"
            f"Telefon: {rez.telefon}\nOda: {rez.oda_no} ({rez.oda_tipi})\n"
            f"Giriş: {rez.giris_tarihi}\nÇıkış: {rez.cikis_tarihi}\n"
            f"Kişi: {rez.kisi_sayisi}\nGece: {rez.gece_sayisi()}\n"
            f"Gecelik fiyat: {rez.gecelik_fiyat:.2f} TL\n"
            f"Toplam: {rez.toplam_tutar:.2f} TL\nDurum: {rez.durum}")


def rezervasyon_durumu(rez):
    if rez.get("durum") in ("İptal", "İptal Edildi"):
        return "İptal Edildi"
    if tarih_ayristir(rez["cikis_tarihi"]) <= date.today():
        return "Tamamlandı"
    return "Aktif"
