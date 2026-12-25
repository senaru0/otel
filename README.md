# otelprojesi
Python ödevimiz için Mini Otel Rezervasyon Sistemi. Sena, Melis ve Elif.


## Çalıştırma

ZIP dosyasını çıkarın ve proje klasöründe `python main.py` komutunu çalıştırın. Python 3 ve Tkinter yeterlidir. Yönetici girişi: `admin` / `1234` (ders projesi için örnek şifre).

- `rooms.json`: mevcut örnek oda verileri; `reservations.json`: başlangıçta boş rezervasyon listesi. Uygulama açıldığında bu dosyalar aynı klasörden okunur.
- `rezervasyon_yoneticisi.py`: eski `rezervasyon_yöneticisi.py` dosyasının import ile uyumlu yeni adı. Eski dosyayı ayrıca tutmak gerekmez.
- `ek_islevler.py`: ek doğrulama, önizleme, müşteri satırları ve yönetici detay fonksiyonları.
- `tarih_islemleri.py`: iki tarih biçimini ayrıştırır, tarih sırasını doğrular ve gece sayısını hesaplar.
- `oda_uygunlugu.py`: tarih çakışması, oda durumu ve kapasiteye göre uygun oda araması.
- `rezervasyon_yoneticisi.py`: rezervasyon numarası üretimi, oluşturma, sorgulama ve iptal. Tarih ve uygunluk metotları yeni modülleri çağırır. Eski `elf.py` kaldırılmıştır.
- `test_rezervasyon.py`: bağımsız örneğin yerini alan 13 otomatik test; `python -m unittest -v test_rezervasyon` ile çalıştırılır.
- `test.py`: önceki test kodu; Tkinter test penceresi elle kapatılmalıdır.
- `test_sonuclari.txt`: geçici JSON dosyalarıyla önceki sürümde yapılan 39 doğrulama kontrolünün ve son modüler düzenlemede yeniden çalıştırılan 13 rezervasyon testinin çıktısı. Linux ortamında Tkinter pencereleri ve callback'ler test edildi, ileti kutuları otomatik yanıtlandı. Windows üzerinde ve birden çok ayrı uygulama süreciyle eşzamanlı kullanım test edilmedi.
- `mini_otel_rezervasyon_sistemi_proje_raporu.txt`: gönderilen orijinal rapor taslağı; değiştirilmedi, yeni işlevlere göre teslim öncesi güncellenmelidir.
