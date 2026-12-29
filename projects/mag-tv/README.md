[← Mehmet Ali Güven](../../README.md) · **Türkçe** · [English](README.en.md)

# MAG TV · NOVA SHARE

**Web 4.1.2 · Android ve Android TV 4.1.2 · MAG Search 0.1.6** &nbsp; [Web uygulamasını aç](https://firstatkoru.vercel.app/)

MAG TV’de film ve dizi keşfi, canlı TV, bölüm takibi ve birlikte izleme deneyimini tek bir arayüzde birleştirdim. **4.1.2 ile tasarımın merkezine içerik, saydamlık ve görsel ahengi aldım.** Koyu, opak kutular yerine arka planın ışığını geçiren berrak cam yüzeyler; ince kenar vurguları, dengeli boşluklar ve sakin mavi tonlar kullandım.

![MAG TV Web 4.1.2: dikey menü, saydam cam kontrolleri ve örnek film kataloğu](assets/v4.1.2/web-home.webp)

*Görüntüler, Web 4.1.2’nin gerçek derlenmiş arayüzü ve Android 4.1.2’nin paketlenmiş WebView arayüzü tarayıcıda çalıştırılarak alındı. Katalog, kaynaklar, sohbet ve katılımcılar gösterim verileridir. Bunlar fiziksel Android TV’den çekilmiş fotoğraflar veya canlı yayın kanıtı değildir.*

## Crystal Glass · Ekranlar arasında tek tasarım dili

Web’de dikey yan menüyü korudum. Arama, içerik kartları, ayarlar, diyaloglar, oynatıcı kontrolleri ve NOVA SHARE panelleri aynı cam malzemeyi kullanıyor. Görsel ağırlığı azaltırken metin kontrastını ve seçili durumların okunabilirliğini korudum. Videonun kendisini karartmadan, yüksek maliyetli canlı bulanıklığı sınırlayan statik geçişler ve düşük maliyetli yüzeyler tercih ettim.

| Arama | Ayarlar |
| :---: | :---: |
| [![Yeni Web arama penceresi](assets/v4.1.2/web-search.webp)](assets/v4.1.2/web-search.webp) | [![Yeni Web ayar ekranı](assets/v4.1.2/web-settings.webp)](assets/v4.1.2/web-settings.webp) |

## NOVA SHARE · Bir ekran, aynı an

![NOVA SHARE 4.1.2: sinema bekleme ekranı, sohbet ve görüşme kontrolleri](assets/v4.1.2/web-nova-share.webp)

Oda içindeki sohbeti, kişiye özel ses kontrollerini ve ekran paylaşımı durumlarını sade, saydam panellerle bir araya getirdim. Oda sahibi katılımı onaylayabiliyor, ekran paylaşımı izinlerini yönetebiliyor ve paylaşımı durdurabiliyor. WebRTC ile ses ve ekran paylaşımı, Cloudflare TURN ile gerektiğinde medya aktarımı için röle bağlantısı sağlanıyor.

Birlikte film seçiminde kullanıcılar öneride bulunup oy verebiliyor. Üyeliği PostgreSQL fonksiyonlarıyla denetledim; her katılımcı ve film çifti için tek bir oy kaydı tutmak üzere benzersiz anahtar ve `ON CONFLICT` kullandım. Supabase Realtime ile değişiklikleri odadaki cihazlara ilettim.

## Android TV · Büyük ekran için yeniden düzenlenen arayüz

![Android TV 4.1.2: yatay kumanda dostu gezinme, geniş film kapağı ve saydam içerik kartları](assets/v4.1.2/android-tv-home.webp)

TV’de kumandanın yön tuşlarıyla erişilebilen yatay gezinmeyi korudum, yinelenen yan paneli kaldırdım. Film görseline daha geniş alan bıraktım. Seçili kartın odak çerçevesi ve ana menünün aktif durumu, kumandayla hangi öğenin açılacağını gösteriyor.

![Android TV 4.1.2: diziler ve kumanda odağı](assets/v4.1.2/android-tv-series.webp)

## Android telefon · Aynı ahenk, dokunmaya uygun düzen

| Ana sayfa | Canlı TV | MAG Search 0.1.6 · Tarayıcı eklentisi |
| :---: | :---: | :---: |
| [![Android mobil ana sayfa](assets/v4.1.2/android-mobile-home.webp)](assets/v4.1.2/android-mobile-home.webp) | [![Android canlı TV](assets/v4.1.2/android-mobile-live.webp)](assets/v4.1.2/android-mobile-live.webp) | [![MAG Search eklentisi, uyumlu kaynak ve dil etiketleri](assets/v4.1.2/mag-search-extension.webp)](assets/v4.1.2/mag-search-extension.webp) |

Mobilde içerik görseli, dokunmaya uygun kontroller ve alt menü aynı görsel dili sürdürüyor. Android oynatıcıda kaynakların sağladığı Türkçe/İngilizce ses ve altyazı bilgilerini ayırt etmeyi, altyazıyı ekranın alt sınırından daha okunabilir bir konuma taşımayı hedefledim. Dil bilgisi doğrulanmadığında kesin bir etiket oluşturulmuyor.

**MAG Search 0.1.6** ile kullanıcı, seçili HTTPS sekmesinde uyumlu video aktarımını açıkça başlatabiliyor veya film/dizi adını MAG TV kataloğuna taşıyabiliyor. Aramada kısa gecikme, tekrar eden istekleri birleştirme, sınırlı önbellek ve yinelenen sonuçları temizleme kullandım. Oturum gerektiren, korumalı veya uyumsuz tüm kaynakların oynatılacağı garanti edilmez.

## Teknik yaklaşım

- Android: Java 17, Kotlin, WebView ve Media3/ExoPlayer; görüntü işleme için C++ ve GLSL.
- Web: JavaScript, Vite, HLS oynatma, erişilebilir ve duyarlı CSS.
- Birlikte izleme: PostgreSQL, Supabase Realtime, WebRTC ve TURN.
- Oynatma senkronizasyonu: küçük zaman farklarında geçici hız düzeltmesi, büyük farklarda hedef sahnenin yüklenmesini bekleyen konum düzeltmesi.
- Performans: katmanlı cam tasarımını video çözme ve görüntü işleme hattından ayrı tuttum; TV’de canlı bulanıklığın maliyetini sınırladım.

Önceki 3.9.6 sürümündeki Dengeli görüntü işleme profili çalışmasında, 720p’den 1080p’ye ölçekleme için çizim planı 12 yerine 8 geçiş öngörüyor; hesaplanan ara doku belleği 111 MiB’den 84 MiB’ye iniyordu. Bunlar planlama değerleridir, fiziksel cihazda ölçülmüş kare hızı veya bellek sonuçları değildir.

## 4.1.2 doğrulama

| Alan | Yerel sonuç |
| --- | --- |
| Web | 193 birim testi geçti; derleme başarılı. |
| Web tarayıcı | Katalog, mobil görünüm, senkron oynatma kontrolleri, oda izinleri, odak ve arama aktarımı senaryoları kontrol edildi. |
| Android | 137 Python testi geçti; hibrit/JVM ve JavaScript kontrol senaryoları da çalıştırıldı. |
| Android arayüz | Telefon ve TV için 360×800, 390×844, 960×540, 1280×720 ve 1920×1080 katalog kontrolleri gerçekleştirildi. |

Fiziksel cihaz performansı ve tüm üçüncü taraf kaynakları ayrı doğrulama gerektirir.

<details>
<summary>Önceki sürüm arşivi · 3.9 / 3.9.6</summary>

[Film oylaması](assets/web/voting.webp) · [Odaya erişim](assets/web/access.webp) · [Katılımcılar](assets/web/participants.webp) · [Oda ayarları](assets/web/room-settings.webp) · [Eski TV diziler görünümü](assets/tv/series.webp)

</details>

[Portföye dön](../../README.md)
