[← Mehmet Ali Güven](../../README.md) · **Türkçe** · [English](README.en.md)

# MAG TV ve NOVA SHARE

**Web 3.9 · Android ve Android TV 3.9.6** &nbsp; [Web uygulamasını aç](https://magtvnova.vercel.app/)

MAG TV’de kullanıcılar film ve dizi keşfedebiliyor, canlı kanalları açabiliyor ve izledikleri bölümleri takip edebiliyor. Birlikte izlemek isteyenler için **NOVA SHARE**’i geliştirdim. Odaya katılanlar film önerebiliyor, oy verebiliyor ve izlerken konuşabiliyor.

![NOVA SHARE’de film adayları, oy seçenekleri ve oda sohbeti](assets/web/voting.webp)

*Görüntüleri uygulamanın web ve Android WebView arayüzlerini tarayıcıda çalıştırarak aldım. Katalog, sohbet, paylaşılan görüntü ve katılımcılar örnek verilerle gösteriliyor.*

## Birlikte film seçmek

Oda sahibi, bağlantıyı açan kişilerin doğrudan katılmasına izin verebiliyor veya her katılım isteğini ayrı ayrı onaylayabiliyor. Bir katılımcı aynı film için fikrini değiştirirse önceki oyunu güncelliyorum. Böylece oy toplamı kişinin düğmeye kaç kez bastığına bağlı kalmıyor.

Üyelik denetimini PostgreSQL fonksiyonlarında yaptım. Her katılımcı ve film çifti için tek oy kaydı tutmak üzere benzersiz anahtar ve `ON CONFLICT` kullandım. Oylama ve oynatma durumundaki değişiklikleri Supabase Realtime üzerinden odadaki cihazlara ilettim.

[Odaya katılım seçenekleri](assets/web/access.webp) · [Katılımcılar ve kişiye özel ses düzeyleri](assets/web/participants.webp) · [Görüntü boyutu ve küçük pencere ayarları](assets/web/room-settings.webp)

## Bağlantı yavaşladığında

Ortak oynatıcıda sunucunun bildirdiği konumu, zaman damgasını ve oynatma durumunu kullanarak izleyicinin hangi saniyede olması gerektiğini hesaplıyorum. Web oynatıcısında her güncellemede ileri geri atlamayı önlemek için üç kural uyguladım.

| Oynatma sırasında zaman farkı | Otomatik düzeltme |
| --- | --- |
| 150 ms’den az | Normal hız korunuyor. |
| 150 ms ile 1,5 saniye arası | Geride kalan oynatıcı 1,035× hıza çıkıyor, öndeki 0,965× hıza iniyor. |
| 1,5 saniyeden fazla | Hedef sahne yüklendiğinde ve bekleme süresi dolduğunda oynatıcı ilgili konuma geçebiliyor. |

Oda sahibinin ileri veya geri sarma komutunu ayrı işledim. Bağlantı yavaşladığında tekrarlanan durum bildirimleri aynı videonun yeniden yüklenmesine yol açmıyor.

![Web 3.9’da paylaşılan ekranın yanında sohbet ve altında görüşme kontrolleri](assets/web/nova-share.webp)

Ekran paylaşımı başlayınca ortak filmin zaman çizelgesini eşitlemeye ara veriyorum. Ses ve görüntü aktarımı için WebRTC kullandım. Cihazlar doğrudan bağlanamazsa medya trafiği Cloudflare TURN üzerinden geçiyor.

## Telefonda dokunma, TV’de yön tuşları

Telefonda ana sayfa, canlı kanallar ve bölüm takibi arasında alt menüyle geçiş yapılabiliyor. Kullanıcı izlediği bölüm sayısını dizi kartında görebiliyor.

| Ana sayfa | Canlı TV | Dizi takibi |
| :---: | :---: | :---: |
| [![Mobil ana sayfa ve film önerisi](assets/mobile/home.webp)](assets/mobile/home.webp) | [![Canlı kanal araması ve kategoriler](assets/mobile/live.webp)](assets/mobile/live.webp) | [![İzlenen bölüm sayıları ve bölüm seçimi](assets/mobile/tracking.webp)](assets/mobile/tracking.webp) |

TV’de kumandanın yön tuşları kartlar arasında odağı taşıyor. Sol menü hangi bölümün açık olduğunu, mavi çerçeve ise OK tuşuna basınca hangi dizinin açılacağını gösteriyor.

![Android TV’de Diziler menüsü açık ve dördüncü kart kumandayla seçili](assets/tv/series.webp)

## Android’de görüntü işleme ve testler

Katalog ile yerel oynatıcı arasındaki bağlantıyı WebView ve Java 17 ile kurdum. Video için Media3/ExoPlayer, ses işleme için Kotlin, görüntü filtreleri için C++ ve GLSL kullandım.

Telefonda Dengeli modda FSRCNNX 16’yı koruyup dört ek filtre geçişini kaldırdım. Android 3.9.6’da 720p’den 1080p’ye ölçekleme örneğinde **12 yerine 8 geçiş** gerekiyor. Ara dokular için hesaplanan bellek ihtiyacı **111 MiB’den 84 MiB’ye** indi. Bu değerler çizim planından hesaplandı. Fiziksel cihazda kare hızı ve bellek kullanımı ayrıca ölçülmeli.

**Test kapsamı** · 3.9.6 sürüm raporunda 245 Android/Robolectric testi geçti. Web’de takılma sonrasında eşitlemeyi, duraklatılmış filme katılmayı ve oylama bittiğinde oynatıcıya dönüşü Node.js testleriyle kontrol ettim.

[Portföye dön](../../README.md)
