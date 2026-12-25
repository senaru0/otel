import json
import os
import tempfile

KLASOR = os.path.dirname(os.path.abspath(__file__))
ROOMS_FILE = os.path.join(KLASOR, "rooms.json")
RESERVATIONS_FILE = os.path.join(KLASOR, "reservations.json")


def _varsayilan_odalar():
    return [
        {"oda_no": "101", "tip": "Tek Kişilik", "kapasite": 1, "gecelik_fiyat": 1500.0},
        {"oda_no": "102", "tip": "Çift Kişilik", "kapasite": 2, "gecelik_fiyat": 2400.0},
        {"oda_no": "201", "tip": "Aile Odası", "kapasite": 4, "gecelik_fiyat": 3600.0},
        {"oda_no": "301", "tip": "Suit Oda", "kapasite": 3, "gecelik_fiyat": 4800.0},
    ]


def json_oku(dosya_adi, varsayilan_veri):
    if not os.path.exists(dosya_adi):
        json_yaz(dosya_adi, varsayilan_veri)
        return list(varsayilan_veri)
    try:
        with open(dosya_adi, "r", encoding="utf-8") as f:
            veri = json.load(f)
        if not isinstance(veri, list):
            raise ValueError(f"{dosya_adi}: JSON dosyasında liste bekleniyor.")
        return veri
    except (json.JSONDecodeError, OSError, UnicodeError) as err:
        raise ValueError(f"Veri dosyası okunamadı: {dosya_adi}") from err


def json_yaz(dosya_adi, veri):
    gecici = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=os.path.dirname(os.path.abspath(dosya_adi)), delete=False) as f:
            gecici = f.name
            json.dump(veri, f, ensure_ascii=False, indent=4, allow_nan=False)
        os.replace(gecici, dosya_adi)
        return True
    except (OSError, ValueError) as err:
        raise ValueError(f"Veri dosyası kaydedilemedi: {dosya_adi}") from err
    finally:
        if gecici and os.path.exists(gecici):
            os.remove(gecici)


def odalari_yukle(dosya_adi=ROOMS_FILE):
    return json_oku(dosya_adi, _varsayilan_odalar())


def odalari_kaydet(odalar, dosya_adi=ROOMS_FILE):
    return json_yaz(dosya_adi, odalar)


def rezervasyonlari_yukle(dosya_adi=RESERVATIONS_FILE):
    from ek_islevler import rezervasyon_durumu
    kayitlar = json_oku(dosya_adi, [])
    for kayit in kayitlar:
        kayit["durum"] = rezervasyon_durumu(kayit)
    return kayitlar


def rezervasyonlari_kaydet(rezervasyonlar, dosya_adi=RESERVATIONS_FILE):
    return json_yaz(dosya_adi, rezervasyonlar)


def verileri_baslat():
    return odalari_yukle(), rezervasyonlari_yukle()

