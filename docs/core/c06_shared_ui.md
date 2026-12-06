# C06.1 · Ortak arayüz ve ana ekran

## Tasarım

Ana ekran, sol marka alanı ve sağ giriş alanı olarak ikiye ayrılır. Lacivert marka alanında altın renkli otel amblemi, STAYORA adı ve kısa Türkçe ürün açıklaması yer alır. Açık renkli alanda karşılama başlığı, müşteri ve yönetici kartları ile sade bir alt bilgi bulunur. Kartlardaki düğmeler mevcut müşteri paneline ve yönetici girişine gider.

`HomePage` bir `ttk.Frame` sınıfıdır. `grid()` sütun ağırlıkları iki bölgeyi orantılı olarak genişletir. Sol alanda amblem ve metinler aynı dikey eksende ortalanır. Sağ alanda eşit ağırlıklı yan sütunlar, pencere genişledikçe boşluğu iki kenara paylaştırır. Kartlar aynı sütunu doldurur ve giriş düğmeleri aynı genişliği kullanır. Karşılama metni kartlara yaklaştırıldı. Alt bilgi, ikinci kartın 12 piksel altında ve sağ kenarıyla hizalıdır. İç satırların ağırlıkları her iki grubu dikeyde ortalar. Marka açıklamaları dar sütuna sığacak şekilde satırlara bölünür. Ana ekranın büyük başlıkları yalnız kendi stilleriyle tanımlıdır.

## Canvas amblemi

`Canvas` üzerindeki dikdörtgenler ve çizgiler çerçeveyi, çatıyı, pencere ve kapıları çizer. Amblem, `grid()` ile yerleştirilen tek bir bileşendir. Piksel koordinatları yalnızca amblemin iç çiziminde kullanılır. Amblem etkileşimli olmadığı için klavye odak sırasına katılmaz.

## Tema ve erişilebilirlik

`apply_theme(root)` ortak ttk stilini bir kez uygular. Mevcut `COLORS` ve `FONT_FAMILY` korunur ve `clam` teması kullanılır. Ortak düğmelerin yüzeyi imleç üzerindeyken, basılıyken ve devre dışıyken ayrı renklerle gösterilir. Klavye odağı için düğmelerde zeminle kontrast oluşturan `focuscolor` ve kenarlık kullanılır. Girdi ve seçim kutuları odaklandığında kenarlık koyulaşır. `App.Treeview` başlıklarında açık zemin, seçiminde lacivert zemin ve beyaz yazı kullanılır.

`ttk.Style.configure()` varsayılan görünümü, `ttk.Style.map()` ise etkileşim durumlarını belirler. Ortak başlık boyutu, düğme dolguları ve tablo satır yüksekliği mevcut ölçülerde kalır. Panel stilleri ve bileşen arayüzleri korunur. Tıklama ve klavyeyle erişilebilen ilk iki eylem müşteri ve yönetici girişleridir.

## Gezinme ve bağımlılıklar

`HomePage(parent, app, service)` kurucusu korunur. Kart düğmeleri `app.show_customer()` ve `app.show_admin_login()` metotlarını çağırır. Yönetim paneline erişim `App.show_admin()` ve servis yetki kontrolünden geçer. `App`, tek Tk kökü ve tek HotelService örneği oluşturur. `main.py` tek ana olay döngüsünü başlatır.

Proje kökünden çalıştırma

```sh
python3 main.py
```

## İlk uygulamanın doğrulaması

Başlangıçta `feature/core` temizdi. Yerel ve uzak `main` ile `feature/core` uçları `335db24` idi. Geçici birleşik kopya için müşteri `5bcefd8` ve yönetim `80d8f04` kullanıldı.

| Kontrol | Gerçek sonuç |
| --- | --- |
| `python3 -m unittest discover -s tests -v` | Başlangıçta 89, değişiklik sonrası 91 test geçti. İki yeni test ortak UI davranışlarını başsız olarak sınar. |
| Aynı komut, geçici birleşik kaynak kopyası | 97 test geçti. |
| Gerçek Tk penceresi, macOS Aqua | 960×640, 1200×760 ve 1440×900 boyutlarında ana ekran bileşenleri görünür kaldı ve ayrılan alana sığdı. |
| Odak ve gezinme | Tk odak durumu, Tab ve Shift+Tab geçişi, iki giriş komutu, yetkisiz yönetim rotası, çıkış ve ortak servis kimliği doğrulandı. Kontrastlı odak rengi ve ttk odak öğesi denetlendi. |
| Ekip panelleri, 960×640 | Dört müşteri alt ekranı ve altı yönetim alt ekranı açıldı. Tema öncesi ve sonrası ayrılan ölçüler, istenen ölçüler ve yönetim alt öğelerinin görünürlük sonuçları aynıydı. |
| Ekran görüntüsü | macOS `screencapture` aracı iki denemede `could not create image from rect` döndürdü. Görüntü dosyası elde edilemedi. |
| `git diff --check` ve üretim verisi | Fark kontrolü geçti. `data/hotel.json` Git özeti `HEAD` ile eşleşti. |

Görsel kontrol, açılan gerçek pencerenin bileşen ölçümlerini ve odak/konum denetimini kapsadı. Ekran görüntüsünden piksel düzeyinde görünüm doğrulaması ve farklı işletim sistemlerinde test yapılmadı.

## Son yerleşim kontrolü

Uygulamanın gerçek Tk penceresi macOS Aqua üzerinde üç boyutta açıldı. Her boyutta marka amblemi ve metinlerin orta ekseni, kartların eşit genişliği, sağ alanın iki yanındaki boşluklar ve alt bilginin pencere içinde kaldığı ölçüldü. Alt bilgi ile son kart arasında 12 piksel boşluk vardı.

| Pencere | Her kartın genişliği | Her giriş düğmesinin genişliği | Alt bilginin pencerenin alt kenarına uzaklığı |
| --- | ---: | ---: | ---: |
| 960×640 | 504 px | 206 px | 132 px |
| 1200×760 | 576 px | 206 px | 192 px |
| 1440×900 | 648 px | 206 px | 262 px |

Tk üzerinde iki düğme arasındaki ileri ve geri odak sırası ile müşteri paneline ve yönetici girişine geçiş doğrulandı. `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` komutuyla 91 test geçti. `git diff --check` temiz sonuç verdi. Bu kontrolde ekran görüntüsü kaydedilmedi.

## Bilinen sınırlar

Önceki ekip denetiminde müşteri aramasında eski sonuçların kalması, yönetim fiyat girişinde `float` dönüşümü, küçük pencerede yönetim yerleşimi ve kaydırma eksikleri, ayrıca yönetim para biçimi farkları kayda alındı. Bu sorunlar panel dallarının kapsamındadır. 960×640 karşılaştırmasında dashboard ve oda yönetimi durum etiketleri her iki tema sürümünde de gizli kaldı. Ana ekran ve ortak tema değişiklikleri panel kaynaklarına uygulanmadı.
