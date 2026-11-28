# MAG TV · NOVA SHARE

### Keşfet. Birlikte seç. Birlikte izle.

**Web · Android · Android TV** &nbsp; / &nbsp; Arayüz tasarımı ve uygulama geliştirme

[Portföy](../../README.tr.md) · [English](README.md) · [Teknik anlatım](TEKNIK-DETAYLAR.tr.md) · [Mimari](ARCHITECTURE.md) · [Testler](TESTING.md)

![MAG TV masaüstü ana sayfa](assets/web/01-home.png)

## Proje

MAG TV, içerik keşfi ve medya oynatmayı NOVA SHARE ortak izleme deneyimiyle birleştiren bir projedir. Kullanıcılar aynı odada film seçebilir, oynatmayı birlikte yönetebilir, sohbet edebilir ve ses veya ekran paylaşımı kontrollerini kullanabilir.

Çalışma; arayüz tasarımı, web geliştirme, Android yerel oynatıcı entegrasyonu, Supabase tabanlı oda mantığı ve cihazın gücüne göre değişen görüntü işleme kararlarını kapsar.

| İhtiyaç | Geliştirilen yaklaşım |
| :--- | :--- |
| Çok sayıda özelliği sade sunmak | Ana akışı öne çıkaran, teknik ayarları gerektiğinde açan düzen |
| Bilgisayar, telefon ve TV'ye uyum | Masaüstünde yan menü, mobilde alt menü, TV'de kumanda kontrolleri |
| Arkadaşlarla ne izleneceğine karar vermek | Oda içinde aday filmler ve ortak oylama |
| TV'de işlem yükünü azaltmak | Mobil/web işleme hattından ayrılan hafif keskinleştirme politikası |

## Arayüz ve kullanıcı deneyimi

Koyu lacivert yüzeyler, mavi vurgu renkleri ve tekrarlanan kart, düğme ve panel yapıları kullanıldı. Kullanıcının o anda yaptığı iş düzenin merkezinde tutuldu: içerik bulmak, arkadaşlarıyla seçim yapmak veya izlemek.

| Tasarım alanı | Yerleşim kararı | Kullanıcıya katkısı |
| :--- | :--- | :--- |
| Görsel hiyerarşi | Büyük içerik görseli, belirgin oynat düğmesi ve daha sade ikincil işlemler | Nereden başlayacağını kolayca anlamak |
| Navigasyon | Masaüstünde sabit yan menü, mobilde kompakt üst bölüm ve alt menü | Ekrana uygun erişim |
| İzleme ekranı | Medya alanı ile sohbet ve katılımcıların ayrılması | İçeriğin odağını korumak |
| Gelişmiş ayarlar | Görüntü, kalite ve altyazı seçeneklerinin bağlamsal açılması | Varsayılan ekranı sade tutmak |
| Durum anlatımı | Yükleniyor, yeniden dene ve boş liste mesajları | Sonraki adımı açık göstermek |

### Masaüstü ekranları

**01 — Ana sayfa:** Açılış görselinde arama, öne çıkan içerik, hızlı erişim ve sol navigasyon yer alır.

**02 — Birlikte film seçimi:** Film bilgisi, oylama, adaylar ve ayrı oda sohbeti.

![MAG TV birlikte film seçimi](assets/web/02-group-voting.png)

**03 — Ortak izleme:** Zaman çizgisi, ses ve kalite seçimleri, senkron durumu ve sohbet.

![MAG TV ortak izleme odası](assets/web/03-watch-party.png)

**04 — Görüntü ayarları:** İçerik türü, hedef çözünürlük ve işleme seçenekleri. Bu görsel web sürümüne aittir.

![MAG TV web görüntü iyileştirme paneli](assets/web/04-enhancement.png)

### Android ekranları

| Ana sayfa | Keşif | Canlı TV |
| :---: | :---: | :---: |
| <img src="assets/mobile/01-home.jpg" width="235" alt="Android ana sayfa"> | <img src="assets/mobile/02-discovery.jpg" width="235" alt="Android keşif ve kaldığın yerden devam"> | <img src="assets/mobile/03-live-tv.jpg" width="235" alt="Android canlı TV ve kanal filtreleri"> |

| NOVA SHARE | Dizi takibi | İndirmeler |
| :---: | :---: | :---: |
| <img src="assets/mobile/04-nova-share.jpg" width="235" alt="Android ortak oda oluşturma"> | <img src="assets/mobile/05-series-tracking.jpg" width="235" alt="Android dizi takibi boş durum"> | <img src="assets/mobile/06-downloads.jpg" width="235" alt="Android indirmeler boş durum"> |

[Mobil oynatıcı hazırlık ekranı](assets/mobile/07-player-loading.jpg)

## Teknik olarak öne çıkanlar

- **Backend:** Supabase Auth, PostgreSQL fonksiyonları ve özel Realtime kanalları; oda kimliği, üyelik ve oynatma durumunu yönetir.
- **Cloudflare:** STUN/TURN, WebRTC ses ve ekran paylaşımının bağlantı katmanındadır. Geçici bağlantı bilgileri sunucuda, üyelik kontrolünden sonra üretilir.
- **Veri yaşam döngüsü:** Normal oda sohbeti veritabanında; anlık geçici mesajlar yalnızca oturum belleğinde tutulur. Ev sahibi odayı herkes için kapattığında odaya bağlı veritabanı kayıtları da silinir.
- **Android:** Java, Media3/ExoPlayer ve ses işlemcisinde Kotlin kullanılır. TV'nin görüntü işleme politikası telefon ve webden ayrıdır.
- **Test:** Node.js, JUnit/Robolectric, SQL, Playwright/Chromium, Python ve EGL/GLES kontrolleri farklı katmanları doğrular.

**[Backend, Cloudflare, veri silme ve testlerin Türkçe açıklaması →](TEKNIK-DETAYLAR.tr.md)**

[Mimari](ARCHITECTURE.md) · [Veri yaşam döngüsü](DATA-LIFECYCLE.md) · [Ürün kararları](PRODUCT-DECISIONS.md) · [Testler ve kanıt](TESTING.md)

<sub>Arayüz ve teknik çalışma portföyü. Teknik açıklamalar incelenen uygulama kaynaklarına dayanır; canlı dağıtım ve cihaz performansı ayrıca takip edilir. Üçüncü taraf içerik görsellerinin hakları ilgili sahiplerine aittir.</sub>
