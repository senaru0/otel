from datetime import datetime


def _tarih_ayristir(tarih_str):
    """Hem YYYY-AA-GG (Sena/Melis) hem GG.AA.YYYY (Elif) formatlarını kabul eder."""
    metin = str(tarih_str).strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(metin, fmt).date()
        except ValueError:
            continue
    raise ValueError("Tarih formatı YYYY-AA-GG (ör. 2026-12-15) veya GG.AA.YYYY (ör. 15.12.2026) olmalıdır.")


def tarih_dogrula(giris_str, cikis_str):
    """Tarihleri kontrol eder ve (giris_date, cikis_date, gece_sayisi) döner."""
    giris = _tarih_ayristir(giris_str)
    cikis = _tarih_ayristir(cikis_str)

    if giris < datetime.now().date():
        raise ValueError("Geçmiş bir tarihe rezervasyon yapılamaz.")
    if cikis <= giris:
        raise ValueError("Çıkış tarihi, giriş tarihinden en az 1 gün sonra olmalıdır.")

    gece_sayisi = (cikis - giris).days
    return giris, cikis, gece_sayisi

