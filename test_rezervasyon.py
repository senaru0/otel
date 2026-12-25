from datetime import date, timedelta
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import storage
from tarih_islemleri import tarih_dogrula
from oda_uygunlugu import uygun_odalari_bul, tarih_cakisiyor_mu
from rezervasyon_yoneticisi import RezervasyonYoneticisi


class RezervasyonTestleri(unittest.TestCase):
    def setUp(self):
        self.giris = date.today() + timedelta(days=1)
        self.cikis = self.giris + timedelta(days=3)
        self.odalar = storage._varsayilan_odalar()
        self.rezervasyonlar = []
        self.sistem = RezervasyonYoneticisi(self.odalar, self.rezervasyonlar)

    def olustur(self, oda_no='102', kisi=2, kaydet=None):
        return self.sistem.rezervasyon_olustur('Deniz', 'Örnek', '05550000000', oda_no,
            self.giris.isoformat(), self.cikis.isoformat(), kisi, kaydet_callback=kaydet or (lambda: None))

    def test_iso_tarih(self):
        self.assertEqual(tarih_dogrula(self.giris.isoformat(), self.cikis.isoformat()), (self.giris, self.cikis, 3))

    def test_noktali_tarih(self):
        self.assertEqual(tarih_dogrula(self.giris.strftime('%d.%m.%Y'), self.cikis.strftime('%d.%m.%Y'))[2], 3)

    def test_ters_tarih(self):
        with self.assertRaises(ValueError): tarih_dogrula(self.cikis.isoformat(), self.giris.isoformat())

    def test_gecmis_tarih(self):
        with self.assertRaises(ValueError): tarih_dogrula((date.today()-timedelta(days=1)).isoformat(), self.cikis.isoformat())

    def test_kapasite(self):
        with self.assertRaises(ValueError): self.olustur(kisi=3)

    def test_gecersiz_kisi(self):
        with self.assertRaises(ValueError): self.sistem.uygun_odalari_bul(self.giris.isoformat(), self.cikis.isoformat(), 0)

    def test_oda_arama(self):
        self.odalar[1]['durum'] = 'Bakımda'
        sonuc, gece = uygun_odalari_bul(self.odalar, [], self.giris.isoformat(), self.cikis.isoformat(), 2)
        self.assertEqual({o['oda_no'] for o in sonuc}, {'201', '301'})
        self.assertEqual(gece, 3)

    def test_tutar_ve_sorgu(self):
        r = self.olustur()
        self.assertEqual(r['toplam_tutar'], 7200)
        self.assertEqual(self.sistem.rezervasyon_sorgula(r['rez_no'].lower()), r)

    def test_cakisma(self):
        self.olustur()
        self.assertTrue(tarih_cakisiyor_mu(self.rezervasyonlar, '102', self.giris, self.cikis))
        with self.assertRaises(ValueError): self.olustur()

    def test_cikis_gunu(self):
        self.olustur()
        self.assertFalse(self.sistem.tarih_cakisiyor_mu('102', self.cikis, self.cikis+timedelta(days=1)))

    def test_iptal(self):
        r = self.olustur()
        self.sistem.rezervasyon_iptal_et(r['rez_no'], kaydet_callback=lambda: None)
        self.assertFalse(self.sistem.tarih_cakisiyor_mu('102', self.giris, self.cikis))
        self.assertEqual(r['durum'], 'İptal Edildi')
        with self.assertRaises(ValueError): self.sistem.rezervasyon_iptal_et(r['rez_no'], kaydet_callback=lambda: None)

    def test_json_kayit(self):
        with TemporaryDirectory() as d:
            f = Path(d)/'reservations.json'
            with patch.object(storage, 'rezervasyonlari_kaydet', wraps=lambda r: storage.json_yaz(f, r)):
                r = self.sistem.rezervasyon_olustur('Deniz', 'Örnek', '05550000000', '102', self.giris.isoformat(), self.cikis.isoformat(), 2)
                self.assertEqual(storage.rezervasyonlari_yukle(f), [r])

    def test_kayit_hatasi(self):
        def hata(): raise ValueError('Dosya hatası')
        with self.assertRaises(ValueError): self.olustur(kaydet=hata)
        self.assertEqual(self.rezervasyonlar, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
