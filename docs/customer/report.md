# Stayora müşteri paneli raporu

## Amaç ve kapsam

Müşteri paneli, kullanıcının odaları listelemesini, tarih ve kişi sayısına göre
uygun oda aramasını, rezervasyon oluşturmasını ve rezervasyon numarasıyla bir
kaydı sorgulayıp iptal etmesini sağlar.

## Uygulama yapısı

`panel.py`, Tkinter `ttk.Frame` bileşenleri arasında geçişi yönetir.
`rooms.py` oda listesini ve arama sonuçlarını `Treeview` tablosunda gösterir.
`booking.py` rezervasyon formunu, fiyat ön izlemesini ve kullanıcı onayını yönetir.
`reservations.py` rezervasyon ayrıntılarını gösterir ve iptal onayını alır.

Arayüz, ortak `HotelService` nesnesini çağırır. Oda uygunluğu, fiyat hesabı ve
rezervasyon kuralları Core’da uygulanır. Rezervasyon verisini JSON dosyasına
ortak veri katmanı yazar.

## Ekranlar ve kullanıcı akışı

### 1. Oda listesi

Tablo oda numarasını, oda türünü, kapasiteyi ve gecelik fiyatı gösterir.

![Oda listesi](01-oda-listesi.png)

### 2. Uygun oda arama

Kullanıcı giriş ve çıkış tarihlerini ve kişi sayısını girer. Form, hatalı tarih
ve kişi sayısı için açıklayıcı mesaj gösterir. Sonuçtan bir oda seçildiğinde oda
numarası, tarihler ve kişi sayısı rezervasyon formuna aktarılır.

![Uygun oda arama sonucu](02-uygun-oda-arama.png)

### 3. Fiyat ön izlemesi ve rezervasyon

Kullanıcı rezervasyonu onaylamadan önce oda numarasını, tarihleri, gece sayısını,
gecelik fiyatı ve toplam tutarı görür. Onay verilirse servis rezervasyonu
oluşturur. Oluşan rezervasyon numarası kopyalanabilir.

![Fiyat ön izlemesi](03-fiyat-on-izleme.png)

### 4. Rezervasyon sorgulama ve iptal

Kullanıcı rezervasyon numarasıyla kayıt ayrıntılarını görür. Aktif rezervasyon
için iptal onayı istenir. İptal edilen kayıt sorgulanabilir kalır ve oda aynı
tarihler için yeniden uygun hâle gelir.

![İptal edilen rezervasyonun sorgu sonucu](04-iptal-edilen-rezervasyon.png)

## Doğrulama

Core güncellemesinden sonra Windows üzerinde Python 3.13.12 ile 96 otomatik
test geçti. Oda arama, rezervasyon oluşturma, sorgulama, iptal ve veri kalıcılığı
geçici bir proje kopyasında gerçek Core ile ayrıca denendi.
Ayrıntılar [test sonuçları dosyasında](test-results.md) yer alıyor.

## Son inceleme düzeltmeleri

Başarılı rezervasyon veya iptalden sonra önceki arama sonuçları ve oda seçim
düğmesi gizlenir. Tarih ve kişi sayısı alanları korunur. Kullanıcı yeniden
arama yaptığında sonuçlar güncel Core verisiyle oluşturulur.

Core tarafından iletilen `HotelError` açıklamaları bir hata penceresinde
gösterilir. Rezervasyon formunun Tab sırası, Fiyatı Gör düğmesinin odak
çerçevesi ve küçük pencerede arama ekranına erişim uygulamada kontrol edildi.

## Akış şemaları

### Uygun oda arama

```mermaid
flowchart TD
    A["Başla: Tarihleri ve kişi sayısını gir"] --> B{"Girdiler geçerli mi?"}
    B -- Hayır --> C["Uyarıyı göster ve formda kal"]
    B -- Evet --> D["Core: Uygun odaları ara"]
    D --> E{"Uygun oda var mı?"}
    E -- Hayır --> F["Boş sonuç mesajını göster"]
    E -- Evet --> G["Odaları göster ve seçimi al"]
    G --> H["Oda ve arama bilgilerini forma aktar"]
    H --> I["Bitiş: Rezervasyon formu açıldı"]
```

### Rezervasyon oluşturma

```mermaid
flowchart TD
    A["Başla: Rezervasyon formunu doldur"] --> B["Core: Fiyat teklifini iste"]
    B --> C{"Teklif alındı mı?"}
    C -- Hayır --> D["Uyarıyı göster ve formda kal"]
    C -- Evet --> E["Gece sayısını ve toplam fiyatı göster"]
    E --> F{"Müşteri bilgileri tamam ve kullanıcı onayladı mı?"}
    F -- Hayır --> G["Bitiş: Kayıt oluşturulmadı"]
    F -- Evet --> H["Core: Uygunluğu yeniden kontrol et ve kaydet"]
    H --> I{"Kayıt başarılı mı?"}
    I -- Hayır --> D
    I -- Evet --> J["Bitiş: Rezervasyon numarasını göster"]
```

### Rezervasyon iptal etme

```mermaid
flowchart TD
    A["Başla: Rezervasyon numarasını sorgula"] --> B{"Kayıt bulundu mu?"}
    B -- Hayır --> C["Uyarıyı göster ve sorgu ekranında kal"]
    B -- Evet --> D["Rezervasyon ayrıntılarını göster"]
    D --> E{"Rezervasyon aktif mi?"}
    E -- Hayır --> F["Bitiş: İptal edilmiş kaydı göster"]
    E -- Evet --> G{"Kullanıcı iptali onayladı mı?"}
    G -- Hayır --> H["Bitiş: Aktif kayıt korunur"]
    G -- Evet --> I["Core: Rezervasyonu iptal et"]
    I --> J{"İptal başarılı mı?"}
    J -- Hayır --> K["Hata mesajını göster"]
    J -- Evet --> L["Bitiş: Güncel kaydı İptal Edildi olarak göster"]
```