# Stayora Premium bileşenleri

Bileşenleri App'in mevcut Tk penceresinde oluşturun. App, tema kurulumunu zaten yapar. Görünümü yerleştiren panel, gezinme geri çağrılarını ve servis verisini sağlar. Her başlıktaki örneği şu bağımsız deneme iskeletinde yorum satırının yerine koyabilirsiniz.

```python
import tkinter as tk
from tkinter import ttk
from ui.theme import apply_theme

root = tk.Tk()
root.geometry("960x640")
apply_theme(root)
# Örneği buraya ekleyin.
root.mainloop()
```

## Tema

`from ui.theme import COLORS, FONT_FAMILY, SPACING, apply_theme`

`apply_theme(root)` mevcut Tk penceresine Clam tabanlı ttk stil ayarlarını uygular. `COLORS` adlandırılmış hex renk sözlüğü, `FONT_FAMILY` sistemin `TkDefaultFont` adı, `SPACING` ise `(4, 8, 12, 16, 24, 32)` demetidir. Başlıklarda ilk uygun serif aile seçilir. Georgia bulunamazsa Times New Roman, Times, Liberation Serif ve DejaVu Serif sırayla denenir. Tk, son seçenek olarak Times ailesi takma adını çözer. Geçerli bir Tk penceresi gerekir ve Tk hataları çağırana iletilir. Örnek uygulama yukarıdaki iskelettedir.

Form stilleri `TEntry` ve `TCombobox`, tablo stilleri `App.Treeview` ve `App.Treeview.Heading` adlarını kullanır. Eylem stilleri `Primary.TButton`, `Secondary.TButton` ve `Danger.TButton` olarak kullanılabilir. `Card.TLabelframe`, `Status.TLabel`, `Success.Status.TLabel`, `Danger.Status.TLabel`, `Success.CardBody.TLabel`, `Danger.CardBody.TLabel`, `Quote.CardBody.TLabel` ve `Occupancy.Horizontal.TProgressbar` mevcut ekranlarda kullanılabilir.

## Sidebar ve Topbar

`from ui.components import Sidebar, Topbar`

- `Sidebar(parent, subtitle, pages, navigate, exit_label, exit_command)` yönetici için dikey gezinme sunar. Çıkış düğmesi alt bölümdedir.
- `Topbar(parent, subtitle, pages, navigate, exit_label, exit_command)` müşteri için üst gezinme sunar. Menü öğeleri kullanılabilir genişliğe göre satıra geçer. Boş `subtitle` alt başlığı gizler.

`pages` sıralı bir iterable veya metin anahtarlı mapping olabilir. Anahtarlar benzersiz sayfa adlarıdır ve düğme metni olarak kullanılır. `navigate(name)` sayfayı açar. `exit_label` çıkış düğmesinin metni, `exit_command()` geri dönüş eylemidir. `.buttons` ad ile ttk düğmesini eşler. `.exit_button` çıkış düğmesidir. `.select(active_page)` rengini günceller. Bilinmeyen bir anahtar veya `None` seçimi temizler. Boş `pages` ile markalama ve çıkış görünür. Gezinme hatalarını panel geri çağrısında işleyin. Düğmeler Tab ile odaklanır, Enter veya Space ile çalışır.

Sidebar stilleri `Sidebar.TFrame`, `Brand.TLabel`, `BrandSubtitle.TLabel`, `Sidebar.TButton` ve `Active.Sidebar.TButton`. Her ikisi ortak Stayora amblemini 40 piksel boyutunda gösterir. Topbar aynı zemin ile `TopbarBrand.TLabel`, `Topbar.TButton` ve `Active.Topbar.TButton` kullanır. Altın renkli aktif düğmenin metni laciverttir.

```python
from ui.components import Sidebar, Topbar

bar = Topbar(root, "Müşteri Paneli", ["Odalar", "Rezervasyon Sorgula"],
             lambda page: bar.select(page), "Ana Sayfa", root.destroy)
bar.pack(fill="x")
bar.select("Odalar")

sidebar = Sidebar(root, "Yönetim Merkezi", ["Genel Bakış", "Raporlar"],
                  lambda page: sidebar.select(page), "Oturumu Kapat", root.destroy)
sidebar.pack(side="left", fill="y")
sidebar.select("Genel Bakış")
```

## PageHeading

`from ui.components import PageHeading`

`PageHeading(parent)` bir ttk Frame oluşturur. `.show(title, description)` iki metni günceller. Boş dizeler ilgili metni temizler. Açıklama genişliğe göre satıra geçer. `.title` ve `.description` ttk etiketleridir. Geçerli Tk ebeveyni ve metin alanları beklenir. Stiller `Title.TLabel` ve `Subtitle.TLabel`.

```python
from ui.components import PageHeading

heading = PageHeading(root)
heading.pack(fill="x", padx=24, pady=16)
heading.show("Odalar", "Oda tiplerini ve kapasitelerini inceleyin.")
```

## Card ve KPICard

`from ui.components import Card, KPICard`

- `Card(parent, title, value="", description="", *, status=None)` başlık, metinsel ya da sayısal değer, açıklama, isteğe bağlı durum ve içerik alanı oluşturur.
- `KPICard(parent, title, value="", description="", *, status=None)` aynı API'yi küçük etiket ve daha büyük değer tipografisiyle sunar.
- `.set_data(title, value="", description="", *, status=None)` gösterilen alanları birlikte değiştirir. `""` ve `None` ile isteğe bağlı alanlar gizlenir. Sayısal sıfır görünür. Geçersiz durum `ValueError` verir.
- `.content` alt widget'ları yerleştirmek için ttk Frame'dir. Örneğin bir oda çizimini veya rezervasyon düğmesini buraya yerleştirebilirsiniz.

Stiller `Card.TFrame`, `Section.TLabel`, `Metric.TLabel`, `CardMuted.TLabel`, `Kpi.TLabel` ve durum rozeti stilleridir.

```python
from ui.components import Card, KPICard, RoomIllustration

room = Card(root, "Çift kişilik oda", description="2 misafir")
room.pack(fill="x", padx=24, pady=8)
RoomIllustration(room.content, "double").pack(fill="x", pady=8)

metric = KPICard(root, "Dolu oda", 0, "Seçili tarih", status="occupied")
metric.pack(anchor="w", padx=24)
metric.set_data("Dolu oda", 12, "Seçili tarih", status="occupied")
```

## ScrollableFrame

`from ui.components import ScrollableFrame`

`ScrollableFrame(parent)` dikey Canvas, ttk Scrollbar ve `.content` adlı iç Frame oluşturur. Widget'ları `.content` içine yerleştirin. İç genişlik, görünüm alanını izler. Boş içerik kaydırma üretmez. `.canvas` ve `.scrollbar` standart Tk/ttk nesneleridir. Örneğin yenilenen listeyi başa almak için `.canvas.yview_moveto(0)` kullanabilirsiniz.

Fare tekerleği imlecin altında bulunan kaydırma alanına yönlendirilir. Canvas odaktayken yukarı/aşağı oklar ve Page Up/Page Down çalışır. `.destroy()` bu örneğin pencere düzeyindeki tekerlek bağlarını kaldırır. `TFrame` ve `TScrollbar` stilleri kullanılır. Geçerli bir Tk ebeveyni gerekir.

```python
from ui.components import Card, ScrollableFrame

scroller = ScrollableFrame(root)
scroller.pack(fill="both", expand=True)
for number in range(1, 18):
    Card(scroller.content, f"Oda {number}").pack(fill="x", padx=16, pady=4)
```

## StatusBadge

`from ui.components import StatusBadge`

`StatusBadge(parent, status=None)` bir ttk Label oluşturur. `.set_status(status)` metni ve ilgili rengi yeniler. `None` etiketi boşaltır. Bilinmeyen anahtar `ValueError` üretir ve mevcut etiket korunur.

| Görsel anahtar | Metin | Stil |
| --- | --- | --- |
| `active` | Aktif | `Success.Badge.TLabel` |
| `cancelled` | İptal edildi | `Danger.Badge.TLabel` |
| `staying` | Konaklıyor | `Success.Badge.TLabel` |
| `upcoming` | Gelecek | `Accent.Badge.TLabel` |
| `completed` | Tamamlandı | `Accent.Badge.TLabel` |
| `occupied` | Dolu | `Success.Badge.TLabel` |
| `available` | Müsait | `Accent.Badge.TLabel` |

Panel, uygun görsel anahtarı servis çıktısından seçer. JSON'a yazılan rezervasyon durumları Core sözleşmesindeki `active` ve `cancelled` değerleridir.

```python
from ui.components import StatusBadge

badge = StatusBadge(root, "active")
badge.pack(anchor="w", padx=24, pady=16)
badge.set_status("staying")
```

## DonutChart ve BarChart

`from ui.components import DonutChart, BarChart`

`DonutChart(parent, data=(), *, width=400, height=240)` dağılım çizer. `BarChart(parent, data=(), *, width=400, height=240)` tek seri çizer. `width` ve `height` başlangıç Canvas boyutlarıdır. Panel `pack(fill="both", expand=True)` veya ağırlıklı `grid` ile büyümeyi sağlar. Boyut ve veri değişikliklerinde Canvas çizimi tamamen yenilenir.

Her ikisinde `.set_data(data)`, `(etiket, değer)` veya `(etiket, değer, renk)` satırlarının sıralı iterable'ını alır. Etiket boş olmayan metindir. Değer sonlu ve sıfır veya daha büyük `int` / `float` olmalıdır. Renk, Tk'nin tanıdığı bir ad veya hex renk dizesidir. Renk atlanırsa ortak palet sırayla kullanılır. Çubuk üzerindeki sıra numarası lejanttaki etiket ve değerle eşleşir. Lejant satırlara geçer. Dar alanlar için kısa etiket ve yeterli grafik yüksekliği kullanın.

Boş seri `Veri yok` gösterir. Sıfır değerli dilimler çizilmez ve lejantta sıfır görünür. Tamamı sıfır olduğunda halka nötr görünür ve çubuklar taban çizgisinde kalır. Biçimi bozuk veri, negatif ya da sonlu olmayan değer ve hatalı renk `ValueError` üretir. Başarısız güncellemede önceki çizim korunur. Grafikler ttk stili yerine `COLORS` ve sistem fontuyla çizilir.

```python
from ui.components import BarChart, DonutChart
from ui.theme import COLORS

donut = DonutChart(root)
donut.pack(fill="both", expand=True, padx=16, pady=8)
donut.set_data([("Dolu", 12, COLORS["success"]), ("Müsait", 8, COLORS["accent-soft"])])

bars = BarChart(root, [("Pzt", 60), ("Sal", 55), ("Çar", 65)])
bars.pack(fill="both", expand=True, padx=16, pady=8)
```

## RoomIllustration, draw_icon ve draw_logo

`from ui.components import RoomIllustration, draw_icon, draw_logo`

`RoomIllustration(parent, room_type, *, width=240, height=112)` dekoratif bir Canvas'tır. `room_type` için `single`, `double`, `family` ve `suite` kullanın. `.set_room_type(room_type)` çizimi değiştirir. Yerleşim büyüdüğünde çizim orantılı ölçeklenir. Bilinmeyen ya da boş oda türü `ValueError` verir ve güncellemedeki önceki çizim korunur. Erişilebilir oda tipi metnini kartta ayrıca gösterin.

`draw_icon(canvas, name, x, y, size=24, *, color=None)` mevcut Canvas'a çizim ekler. Geçerli adlar `room`, `reservation`, `guest`, `admin` ve `report`. Boş ya da bilinmeyen ad `ValueError` verir. `draw_logo(canvas, x, y, size)` simetrik otel cephesini, merkezi girişi ve beş altın yıldızı tek Stayora amblemi olarak çizer. Yıldızlar kurgusal marka dekorasyonudur ve otel sınıflandırması ifade etmez. `x` ve `y` sol üst koordinatlar, `size` piksel cinsinden boyuttur. Her iki fonksiyon da öğe kimliklerinin demetini döndürür. Çağıran, geçerli Canvas, sayısal koordinatlar ve pozitif boyut sağlar. Hatalı Tk çizim seçenekleri Tk hatası olarak çağırana iletilir. İkon varsayılan olarak lacivert, logo altındır. Çizimler ttk stiline ve oda verisine bağımlı değildir.

```python
from ui.components import RoomIllustration, draw_icon, draw_logo
from ui.theme import COLORS

room = RoomIllustration(root, "suite")
room.pack(fill="x", padx=16, pady=8)

symbols = tk.Canvas(root, width=128, height=72, background=COLORS["navy"])
symbols.pack(anchor="w", padx=16)
draw_logo(symbols, 8, 8, 56)
draw_icon(symbols, "reservation", 82, 22, color=COLORS["accent"])
```

## HomePage

`from ui.home import HomePage`

`HomePage(parent, app, service)` App'in giriş rotasıdır. `parent` mevcut App container'ı, `app` mevcut gezinme nesnesi, `service` App'in paylaşılan servisidir. Giriş düğmeleri `app.show_customer()` ve `app.show_admin_login()` çağrılarını yapar. İlk Tab durağı müşteri, ikincisi yöneticidir. İki düğme de Enter ve Space ile çalışır. Sol sütunda beş yıldızlı ortak amblem, büyüklüğe uyarlanan ince çerçeve ve serif kelime markası bulunur. Sağ sütundaki karşılama metni ile iki eş genişlikte kart girişleri sunar. Ekran veri gerektirmediğinden boş otel verisi girişleri etkilemez. Gezinme ve servis hataları için sorumlu ekranın mevcut davranışı geçerlidir. Stiller `Sidebar.TFrame`, `HomeBrand.TLabel`, `HomeSignature.TLabel`, `HomeBrandBody.TLabel`, `HomeEyebrow.TLabel`, `HomeTitle.TLabel`, `Subtitle.TLabel`, `Card.TFrame`, `Section.TLabel`, `CardBody.TLabel`, `Primary.TButton` ve `Secondary.TButton`.

Uygulamanın gerçek başlangıç yolu bu ekranı oluşturur.

```bash
python3 main.py
```
