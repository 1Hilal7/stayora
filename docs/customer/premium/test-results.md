# Premium Müşteri Paneli Test Sonuçları

## M00 başlangıç kontrolü

- Başlangıç dalı `feature/premium-ui`, commit `c7efa2a`.
- Çalışma dalı `feature/premium-customer`. Test öncesinde müşteri kodu değiştirilmedi.
- Ekip lideri aynı başlangıç sürümünde macOS üzerinde 134 testin tamamının geçtiğini doğruladı.
- Windows komutu `py -3.13 -m unittest discover -s tests -v`.
- Windows sonucu 134 test çalıştı, 132 başarılı, 2 başarısız.
- Windows ekranı 1536×864. Tk pencere üst sınırı 1540×845.

| Ortak test | Senaryo | Beklenen | Ölçülen | Sonuç |
| --- | --- | --- | --- | --- |
| `test_existing_panels_and_all_routes_with_real_service_at_all_sizes` | 1440×900 | 1440×900 | 1440×845 | FAIL · Ekran yüksekliği sınırı |
| `test_home_callbacks_and_keyboard_focus_at_all_sizes` | 1440×900 | 1440×900 | 1440×845 | FAIL · Ekran yüksekliği sınırı |

İki test boyut karşılaştırmasında durdu. Ekip lideri 1440×900 kontrolünü nihai
entegrasyonda uygun ekranda yeniden çalıştıracak. Geliştirme sırasında 960×640
ve 1200×760 boyutlarında görsel kontroller yapılacak. Yeni test hataları bu
başlangıç bulgularından ayrı değerlendirilecek.

## M01 · Üst menü ve sayfa geçişleri

- Windows otomatik test sonucu: 134 test, 132 başarılı, 2 başarısız.
- Başarısızlıklar M00'daki iki ortak 1440×900 senaryosuyla aynı.
  Her ikisinde de 1440×845 ölçüldü.
- 960×640 ve 1200×760: Menü, sayfa başlıkları, aktif sayfa vurgusu ve
  ana ekrana dönüş uygulamada doğrulandı.
- 960×640: Tab ve Enter ile menüde gezinme doğrulandı.
- 1440×900 kontrolü ekip liderinin nihai entegrasyon testine bırakıldı.

### M02 — Oda listesi ve arama

- Windows'ta 960×640 boyutunda 20 oda listelendi. Kart görünümünde en sona kadar kaydırıldı ve son oda tablo görünümünde de bulundu.
- Fiyat ve oda türü filtreleri birlikte çalıştı. Ters fiyat aralığında uyarı gösterildi. Arama kriteri değişince eski sonuçlar gizlendi.
- Karttan seçilen oda, konaklama bilgileriyle birlikte rezervasyon formuna aktarıldı.

### M03 — Fiyat teklifi ve rezervasyon

- Fiyat özetinde oda türü, tarihler, gece sayısı ve toplam tutar gösterildi. Tarih değişince eski özet temizlendi. Yeniden fiyat istendiğinde güncel teklif gösterildi.
- Geçici JSON kopyasında gerçek Core servisiyle rezervasyon oluşturuldu. Numara kopyalandı ve uygulama yeniden açıldığında kayıt Aktif olarak sorgulandı.

### M04 — Rezervasyon sorgusu ve iptal

- İptal onayında Hayır seçilince kayıt Aktif kaldı. Evet seçilince durum İptal Edildi oldu. Uygulama yeniden açıldığında iptal durumu korundu.
- Sorgu ekranındaki Numarayı Kopyala düğmesi çalıştı. Bulunmayan bir numara sorgulandığında uyarı gösterildi ve önceki kayda ait kopyalama düğmesi gizlendi.

### M05 — Son testler

- Windows'ta 960×640 boyutunda, Tab ile Sorgula düğmesine geçildi ve odak çerçevesi görüldü. Space ile boş rezervasyon numarası uyarısı açıldı.
- `py -3.13 -m unittest discover -s tests -v` komutuyla 136 test çalıştı. 134 test geçti. Başlangıçtaki iki pencere boyutu kontrolü 1440×900 beklerken Tk 1440×845 açtığı için başarısız oldu. Bu kontroller uygun ekran ortamında tekrar çalıştırılacak.
- Son kod testiyle birlikte çalıştırılan `git diff --check` uyarı vermedi. Paylaşılan Git durumu çıktısında `data/hotel.json` değişikliği görünmedi.