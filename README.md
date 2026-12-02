# STAYORA

Stayora, müşterilerin otel odası arayıp rezervasyon yapmasını ve yöneticilerin oda, rezervasyon ve doluluk bilgilerini yönetmesini hedefleyen üç kişilik bir üniversite projesidir.

## Kurulum ve çalıştırma

Python 3.11 veya üzerini ve Tkinter desteğini kurun. CI Python 3.12 kullanır. Proje Python standart kütüphanesi, Tkinter/ttk ve JSON kullanır.

```bash
git clone https://github.com/1Hilal7/stayora.git
cd stayora
python -m tkinter
python main.py
```

İlk Python komutu Tkinter kurulumunu doğrulamak için örnek pencere açar. Pencereyi kapatınca uygulamayı başlatın. Sisteminizde komut `python3` ise tüm örneklerde onu kullanın.

```bash
python -m unittest discover -s tests -v
```

Testler grafik ekran açmadan çalışır.

## Mimari ve ekip

| Geliştirici | Sorumluluk |
| --- | --- |
| 1 | `main.py` ve `app.py` ile uygulama ve gezinme, `core/` ile iş kuralları ve JSON erişimi, `ui/` ile ortak arayüz ve tema, ekip entegrasyonu |
| 2 | `ui/customer/` altında müşteri paneli ve müşteri testleri |
| 3 | `ui/admin/` altında yönetici girişi, yönetim paneli ve yönetici testleri |

Her ekran tek App üzerinden açılan bir ttk Frame'dir. Ekranlar aynı HotelService nesnesini kullanır. Proje kökündeki `data/hotel.json` örnek veriyi içerir. Ortak sözleşme [PROJECT_SPEC.md](PROJECT_SPEC.md), Git iş akışı [CONTRIBUTING.md](CONTRIBUTING.md) dosyasındadır.

## Mevcut durum

C00 kapsamında ana sayfa, geçici müşteri ve yönetici ekranları, maskeli demo yönetici girişi ve oturum kontrolü hazırdır. Sözleşmedeki demo giriş bilgileriyle yönetici ekranına erişilebilir. Rezervasyon, oda yönetimi, istatistik ve JSON okuma/yazma sonraki geliştirme aşamasındadır. İşlemlerin servis imzaları hazırdır ve tamamlanmamış işlemler `NotImplementedError` üretir.
