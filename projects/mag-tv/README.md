[← Mehmet Ali Güven](../../README.md) · **Türkçe** · [English](README.en.md)

# MAG TV · NOVA SHARE

**Web 4.2.0 · Android / Android TV 4.2 (420000)** · 29 Aralık 2026 &nbsp; [Web uygulamasını aç](https://firstatkoru.vercel.app/)

MAG TV’de film ve dizi keşfini, canlı TV’yi, izleme takibini ve arkadaşlarla birlikte izlemeyi tek deneyimde birleştirdim. 4.2 sürümünde tasarımın yanı sıra oynatıcı yerleşimi, altyazı hizalaması, gezinme ve tam ekran davranışını geliştirdim.

## Web 4.2.0 · NOVA Orbit

![MAG TV Web 4.2.0: kristal mavi arayüz, yan menü ve katalog](assets/v4.2/web-home.webp)

- Kristal mavi NOVA SHARE kimliği, orbital logo, sinema arka planı ve düşük maliyetli ortam hareketleri.
- Tam ekranda kontroller boşta otomatik gizleniyor; fare hareketiyle yeniden açılıyor. 10 saniye geri/ileri ve oynat/duraklat ortada, oda araçları sağda.
- Tam genişlikte zaman çizelgesi, video oranını koruyan varsayılan görünüm ve isteğe bağlı ekranı doldurma.
- Sesli açılış videosu, atlama seçeneği ve tarayıcı otomatik oynatma kısıtladığında açıkça sesli başlatma seçeneği.
- Uyumlu medya kaynağı seçimi ve oynatıcıya aktarımında kaynak bilgileri korunuyor; geç gelen yanıtların yeni seçimi ezmesi engelleniyor.

### NOVA SHARE · Web odası

![MAG TV Web 4.2.0 NOVA SHARE: ekran paylaşımı, sinema bekleme ekranı ve oda sohbeti](assets/v4.2/web-nova-share.webp)

![MAG TV Web 4.2.0 NOVA SHARE: ortak oynatıcı, oynatma kontrolleri ve sohbet](assets/v4.2/web-nova-playback.webp)

### Web · Telefon tarayıcısı

| Ana sayfa | Ayarlar | Dizi takibim |
| :---: | :---: | :---: |
| [![MAG TV 4.2.0 mobil web ana sayfası](assets/v4.2/web-mobile.webp)](assets/v4.2/web-mobile.webp) | [![MAG TV 4.2.0 mobil web ayarları](assets/v4.2/web-mobile-settings.webp)](assets/v4.2/web-mobile-settings.webp) | [![MAG TV 4.2.0 mobil web dizi takibi](assets/v4.2/web-mobile-tracking.webp)](assets/v4.2/web-mobile-tracking.webp) |

Web alanındaki altı görüntü, geliştiricinin 29 Aralık 2026 tarihinde paylaştığı gerçek masaüstü ve telefon tarayıcısı ekran görüntüleridir. Telefon tarayıcısı görünümü, aşağıdaki Android APK arayüzünden ayrıdır. Ekran görüntüleri tek başına tüm oynatma kaynaklarının, oda özelliklerinin veya cihaz performansının doğrulandığı anlamına gelmez.

## Android TV 4.2 · NOVA Alignment & Motion

![Android TV 4.2: kumanda dostu üst gezinme, sinematik katalog ve kozmik atmosfer](assets/v4.2/android-tv-home.webp)

- Oynatıcı kontrollerinde simetrik güvenli alanlar, merkezlenmiş tuşlar ve zaman etiketleri.
- Altyazı alanı tam ekranın değil, görünür video alanının boyutuna göre yerleşiyor; video yüzeyi yeniden kurulmadan çalışılıyor.
- Katalog kapakları hizalandı, iki satırlık başlık alanları tutarlılaştırıldı; kart sayıları ve oranları korundu.
- Daha canlı NOVA atmosferi, sınırlı kaydırma paralaksı, kısa ışık vurguları ve azaltılmış hareket / TV güç politikası desteği.
- Yıldız biçimli sarma göstergesi ve 10 saniyelik görsel geri bildirim korundu.

![Android TV 4.2: diziler kataloğunda tutarlı kart ve başlık yerleşimi](assets/v4.2/android-tv-series.webp)

## Android telefon 4.2 · Dokunmaya uygun NOVA

| Ana sayfa | Canlı TV |
| :---: | :---: |
| [![Android telefon 4.2 ana sayfa](assets/v4.2/android-mobile-home.webp)](assets/v4.2/android-mobile-home.webp) | [![Android telefon 4.2 canlı TV arayüzü](assets/v4.2/android-mobile-live.webp)](assets/v4.2/android-mobile-live.webp) |

Android ekranları, 4.2 APK’sındaki gerçek WebView varlıkları ve yerel örnek katalogla tarayıcıda görüntülendi. TV için 1440×810 (16:9), telefon için 390×844 görünüm alanı kullanıldı. Android'in doğal oynatıcısı, fiziksel TV performansı veya üçüncü taraf yayınlarının çalışması bu görüntülerle doğrulanmış sayılmaz.

## NOVA SHARE · Bir ekran, aynı an

Oda üyeliği, senkron oynatma, sohbet, kişiye özel ses kontrolleri ve ekran paylaşımı korunuyor. Oda sahibi katılımı onaylayabiliyor, paylaşım izinlerini yönetebiliyor ve paylaşımı durdurabiliyor. Film önerisi ve oylamada katılımcı başına bir kayıt için PostgreSQL benzersiz anahtarı ve çakışma yönetimi; oda değişikliklerini aktarmak için Supabase Realtime kullanıyorum.

**MAG Search 0.1.6**, kullanıcının seçtiği uyumlu tarayıcı sekmesinden medya kaynağı aktarma veya katalogda arama başlatma akışını destekliyor. Korumalı, oturuma bağlı ya da uyumsuz kaynakların oynatılması garanti edilmiyor.

## Teknik yaklaşım

- Android: Java 17, Kotlin, WebView ve Media3/ExoPlayer; görüntü işleme için C++ ve GLSL.
- Web: JavaScript, Vite, HLS oynatma, erişilebilir ve duyarlı CSS.
- Birlikte izleme: PostgreSQL, Supabase Realtime, WebRTC ve TURN.
- Senkronizasyon: küçük zaman farklarında geçici hız düzeltmesi, büyük farklarda hedef konumun yüklenmesini bekleyen düzeltme.
- Performans: cam katmanları video çözme hattından ayrı; sürekli animasyon yerine sınırlandırılmış, kısa hareketler.

## Sürüm doğrulaması

| Alan | Doğrulama kapsamı |
| --- | --- |
| Web 4.2.0 | Sürüm kaydında üretim derlemesi ve 195 birim testi başarılı; Chromium katalog, oynatma, açılış videosu, oda ve tam ekran kontrolleri yerel test verileriyle kontrol edildi. |
| Android 4.2 | İmzalı APK paketi hazırlandı. Portföy için APK'daki gerçek WebView arayüzü örnek verilerle görüntülendi. |
| Fiziksel cihazlar | Gerçek TV/telefon oynatma performansı, altyazının doğal oynatıcıdaki konumu ve üçüncü taraf kaynaklar ayrı cihaz doğrulaması gerektirir. |

<details>
<summary>Önceki sürüm arşivi · 4.1.2 ve 3.9.6</summary>

**4.1.2 · NOVA Crystal Glass:** [Web katalog](assets/v4.1.2/web-home.webp) · [NOVA SHARE](assets/v4.1.2/web-nova-share.webp) · [Web arama](assets/v4.1.2/web-search.webp) · [Web ayarları](assets/v4.1.2/web-settings.webp) · [Android TV](assets/v4.1.2/android-tv-home.webp) · [TV dizileri](assets/v4.1.2/android-tv-series.webp) · [Android mobil](assets/v4.1.2/android-mobile-home.webp) · [Canlı TV](assets/v4.1.2/android-mobile-live.webp) · [MAG Search eklentisi](assets/v4.1.2/mag-search-extension.webp)

**3.9 / 3.9.6:** [Film oylaması](assets/web/voting.webp) · [Odaya erişim](assets/web/access.webp) · [Katılımcılar](assets/web/participants.webp) · [Oda ayarları](assets/web/room-settings.webp) · [Eski TV diziler görünümü](assets/tv/series.webp)

3.9.6 Dengeli görüntü işleme profilinin 720p → 1080p çizim planı 12'den 8 geçişe, hesaplanan ara doku belleği 111 MiB'den 84 MiB'ye indirilmişti. Bunlar planlama değerleridir, fiziksel cihazda ölçülmüş FPS veya bellek sonuçları değildir.

</details>

[Portföye dön](../../README.md)
