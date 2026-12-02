# Stayora AI çalışma kuralları

Her görevden önce PROJECT_SPEC.md dosyasının tamamını, mevcut dalı ve çalışma ağacını incele. Değişiklik planını, dosyaları ve bağımlılıkları belirt. Sözleşmede belirsizlik veya çelişki varsa ilgili kısmı raporla ve o konuda ekip kararı al. Sözleşme ancak ekip lideri ve diğer iki geliştiricinin onayıyla değişir.

| Geliştirici | Dal | Düzenleyebileceği dosyalar |
| --- | --- | --- |
| 1 | `feature/core` | `main.py`, `app.py`, `core/*.py`, `ui/` altındaki ortak Python dosyaları, `data/hotel.json`, `tests/test_core.py`, `docs/core/`, `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `.gitignore`, `.github/` yapılandırması |
| 2 | `feature/customer` | `ui/customer/*.py`, `tests/test_customer.py`, `docs/customer/` |
| 3 | `feature/admin` | `ui/admin/*.py`, `tests/test_admin.py`, `docs/admin/` |

İlk ortak iskeleti Kişi 1 hazırlar. Sonraki çalışmalarda her geliştirici yalnızca tablodaki dosyaları ve sözleşmede belirtilen `docs/` klasörlerindeki kendi numaralı belgelerini düzenler. Başka bir geliştiricinin dosyasını düzenleme, silme veya taşıma. Ortak bir değişiklik gerekiyorsa issue aç ve dosyayı, fonksiyonu, gerekçeyi ve etkilenen tarafları belirt.

`PROJECT_SPEC.md` dosyasının sorumlusu Kişi 1'dir. İlk iskeletin commit'ine bu dosyayı ekle ve PR dosya listesinde bulunduğunu doğrula. Git komutlarının adım adım örnekleri CONTRIBUTING.md dosyasındadır.

- Servis imzalarını, dönüş alanlarını, veri şemasını, route'ları veya tema sözleşmesini tek taraflı değiştirme. Eksik API için imzayı ve ihtiyacı Kişi 1'e bildir.
- UI, App'in oluşturduğu tek HotelService nesnesini kullanır. İş kuralları core'da kalır. JSON'a yalnız JsonRepository yazar. Mock nesneleri yalnız testte kullan.
- Tek Tk ve tek mainloop kullan. Yönetim ekranını servis yetki kontrolünden geçir. Kullanıcı metinlerini Türkçe, kod adlarını İngilizce yaz. Standart kütüphane dışı bağımlılık ekleme.
- Her değişiklikte `python -m unittest discover -s tests -v` çalıştır. JSON testlerinde geçici dizin kullan. Başarı testi yalnız tamamlanmış davranışı doğrulasın. GUI değişikliklerinde mümkünse görünür oturumda gezinmeyi ve klavye kullanımını kontrol et. Çalıştırılmayan kontrolleri belirt.
- Diff'i incele ve her dosyayı yoluyla ayrı seçerek sahnele. Force push, yıkıcı Git komutları ve toplu sahneleme yasaktır. `main` dalına doğrudan push yapma. PR incelemesinden sonra birleştirmeyi Kişi 1 yapar ve ortak değişiklikleri duyurur.
- Teslim özetinde dosyaları, komutları, gerçek test sonuçlarını, açık sorunları ve sonraki adımı belirt. Öğrenciye işleyişi ve hata durumlarını açıkla.
