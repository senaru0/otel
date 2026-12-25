import validators
from tarih_islemleri import _tarih_ayristir, tarih_dogrula

IPTAL_DURUMLARI = ("İptal", "İptal Edildi")


def tarih_cakisiyor_mu(rezervasyonlar, oda_no, yeni_giris, yeni_cikis):
    """Belirtilen oda için aktif rezervasyonlarla tarih çakışması olup olmadığını kontrol eder."""
    for rez in rezervasyonlar:
        if str(rez.get("oda_no", "")).strip() == str(oda_no).strip() and rez.get("durum") not in IPTAL_DURUMLARI:
            mevcut_giris = _tarih_ayristir(rez["giris_tarihi"])
            mevcut_cikis = _tarih_ayristir(rez["cikis_tarihi"])

            # Çıkış günü yeni girişe izin veren çakışma kontrolü
            if yeni_giris < mevcut_cikis and yeni_cikis > mevcut_giris:
                return True
    return False


def uygun_odalari_bul(odalar, rezervasyonlar, giris_str, cikis_str, kisi_sayisi):
    """Kapasite, oda durumu ve tarih uygunluğuna göre müsait odaları listeler."""
    giris, cikis, gece_sayisi = tarih_dogrula(giris_str, cikis_str)

    ok, kisi_sayisi = validators.pozitif_tam_sayi_dogrula(kisi_sayisi, "Kişi sayısı")
    if not ok:
        raise ValueError(kisi_sayisi)

    uygun_odalar = []
    for oda in odalar:
        if oda.get("durum", "Aktif") != "Aktif":
            continue
        if int(oda["kapasite"]) >= int(kisi_sayisi):
            if not tarih_cakisiyor_mu(rezervasyonlar, oda["oda_no"], giris, cikis):
                uygun_odalar.append(oda)
    return uygun_odalar, gece_sayisi

