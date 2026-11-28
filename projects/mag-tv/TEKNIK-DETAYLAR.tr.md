# MAG TV — Teknik anlatım

[Proje](README.tr.md) · [English architecture](ARCHITECTURE.md) · [Veri tabloları](DATA-LIFECYCLE.md) · [Testler](TESTING.md)

MAG TV'nin geliştirme çalışması; arayüz, Android oynatıcı, gerçek zamanlı oda sistemi, veri yönetimi ve cihazlara göre performans kararlarını birlikte kapsar. Aşağıdaki anlatım, web ve Android uygulamalarının incelenen kaynaklarına dayanır.

## Hangi yazılımı nerede kullandık?

| Katman | Kullanılan teknoloji | Ne için kullanıldı? |
| :--- | :--- | :--- |
| Web arayüzü | JavaScript, HTML/CSS, Vite | İçerik keşfi, oda ekranları, menüler ve web derlemesi |
| Web video | HLS.js ve tarayıcı medya API'leri | Uyumlu HLS akışları, oynatma, ses ve altyazı kontrolleri |
| Android | Ağırlıklı Java 17; ses işlemcisinde Kotlin; WebView | Yerel ekranlar, web entegrasyonu ve ses işleme |
| Android oynatıcı | Media3 / ExoPlayer, SurfaceView | Yerel video oynatma ve cihaz politikaları |
| Backend | Supabase ve PostgreSQL | Oda, üye, mesaj, oylama ve oynatma durumunun tutulması |
| Sunucu işlemleri | PostgreSQL fonksiyonları ve TypeScript Supabase Edge Functions | Yetki kontrolü, oda komutları, katalog ve geçici bağlantı bilgileri |
| Oturum | Supabase Auth | Anonim fakat kimliği doğrulanmış kullanıcı oturumu |
| Anlık durum | Özel Supabase Realtime kanalları | Oda değişince ilgili istemcilere yenileme bildirimi |
| Ses ve ekran paylaşımı | WebRTC | Eşler arasında medya ve veri kanalı bağlantıları |
| Ağ bağlantısı | Cloudflare STUN/TURN | Doğrudan bağlantının kurulamadığı ağlarda aktarım seçeneği |
| İçerik bilgileri | TMDB entegrasyonu | Başlık, afiş ve keşif metaverisi |
| Sürüm ve teslim | Git, GitHub, GitHub Actions; webde Vercel yapılandırması | Kod geçmişi, seçili test/derleme akışları ve web yayın ayarları |

## Backend tam olarak ne yapıyor?

İstemci, Supabase Auth üzerinden oturum kimliğini alır. Odayı oluşturma, katılma, kabul etme, mesaj gönderme veya oynatmayı değiştirme gibi işlemler backend'deki RPC fonksiyonlarına gider.

Sunucu, işlemi yapanın kimliğini ve oda içindeki yetkisini kontrol eder. Böylece bir düğmenin arayüzde gizli olması tek başına yetkilendirme sayılmaz. Oda verileri özel şemadadır; doğrudan istemci tablo izinleri kapalı, RLS açıktır.

PostgreSQL; odanın içeriğini, oynatma konumunu, zaman damgasını, sürümünü, üyelerini ve normal sohbet kayıtlarını tutar. Realtime, yetkili istemciye değişiklik bildirir; istemci güncel durumu yetkisi kontrol edilen bir istekle yeniden alır.

**Örnek:** Ev sahibi videoyu duraklattığında ortak durum sunucuda güncellenir. Diğer istemciler bildirimi alıp yeni durumu okuyarak oynatıcılarını eşgüdümler. Geç katılan kişi de odanın güncel durumunu alır.

Kaynak: web `src/service.js`, `src/sync.js` ve `supabase/migrations/` altındaki oda fonksiyonları.

## Cloudflare'ı nasıl kullandık?

Bu projede doğrulanan kullanım **Cloudflare Realtime STUN/TURN** entegrasyonudur. İki cihazın doğrudan WebRTC bağlantısı kuramadığı durumlarda TURN bir aktarım yolu sağlayabilir. Kullanım amacı ses ve ekran paylaşımı bağlantısını desteklemektir.

1. İstemci, oturumuyla Supabase'deki `nova-turn` fonksiyonuna istek gönderir.
2. Fonksiyon, kullanıcının kabul edilmiş oda üyesi olduğunu ve istek sınırlarını kontrol eder.
3. Cloudflare API bilgileri sunucu ortamında tutulur.
4. Backend, Cloudflare'dan **600 saniyelik, yani 10 dakikalık** geçici TURN bilgileri ister.
5. İstemci bu bilgileri WebRTC bağlantısında kullanır. Uzun ömürlü Cloudflare API anahtarı istemciye verilmez.

Cloudflare bilgileri yapılandırılmamışsa kod yalnızca STUN döndürür ve rölenin kullanılamadığını belirtir. Bu mod, TURN aktarımı sağlıyor gibi sunulmaz.

**Nerede geçiyor?** Web deposundaki `supabase/functions/nova-turn/index.ts`, istemci isteği için `src/service.js`, bağlantı seçenekleri için `src/ice.js`.

MAG TV kaynaklarında doğrulanan bu rol, Cloudflare Pages/Workers ile web sitesi barındırmaktan farklıdır. Web uygulamasında Vercel derleme ve yönlendirme ayarları bulunuyor. Başka bir müşteri sitesindeki Cloudflare kurulumunu MAG TV'ye aitmiş gibi anlatmıyoruz.

## Veriler nerede ve nasıl tutuluyor?

| Veri | Tutulduğu yer | Sebep |
| :--- | :--- | :--- |
| Oda ve oynatma durumu | Supabase PostgreSQL | Odadaki herkes için ortak durum |
| Normal oda sohbeti | Odaya bağlı veritabanı kayıtları | Oda içinde yakın geçmişin görünmesi |
| Film adayları ve oylar | Odaya bağlı PostgreSQL tabloları | Ortak kararın tutulması |
| WebRTC kurulum sinyalleri | Kısa ömürlü backend kayıtları | Bağlantı kurulurken bilgi alışverişi |
| Geçici anlık mesaj | WebRTC veri kanalı ve oturum belleği | Kalıcı sohbet geçmişi oluşturmamak |
| Android izleme geçmişi ve dizi takibi | Uygulamanın özel SharedPreferences alanı | Kaldığı yeri ve bölüm ilerlemesini saklamak |
| Katalog önbelleği | Backend veritabanı | Aynı dış servis isteğini gereksiz tekrarlamamak |
| Video önbelleği | Android uygulama önbelleği | Uygun medya parçalarını yeniden kullanmak |

Ses ve ekran görüntüsü kareleri, incelenen oda sisteminde veritabanına video dosyası olarak kaydedilmez; WebRTC medya yolundan taşınır.

## Otomatik silme tam olarak nasıl oluyor?

**Ev sahibi odayı herkes için kapatırsa:** Backend önce katılımcılara bildirim hazırlayıp aynı işlem içinde oda kaydını siler. `ON DELETE CASCADE` ilişkileri; üyelik, normal mesajlar, sinyaller, eşlemeler, cihaz bağlantıları, komutlar ve seçim/oy verilerini de temizler. İlgisiz odalar bu işleme dahil değildir.

**Odanın süresi dolarsa:** Varsayılan oda ömrü sekiz saattir. Süresi dolmuş odaya işlem yapılmaz. Fiziksel temizleme ise daha sonra yeni oda oluşturma isteği geldiğinde, süresi bir saatten fazla geçmiş odalar için çalışır. Dolayısıyla tam sekizinci saatte çalışan zamanlayıcı var demek doğru olmaz; kaynakta doğrulanan yöntem istek sırasında temizliktir.

| Veri | Temizleme / sınır |
| :--- | :--- |
| Normal oda mesajları | Yeni mesaj yazıldığında son 200 kayıt korunur; oda silinince kalanlar da silinir |
| Geçici anlık mesajlar | Yalnızca son mesaj bellekte; yenisi gelince, okununca veya en geç üç dakikada kaldırılır |
| Anlık mesaj okuma | Görünür mesaj sekiz saniye sonra otomatik okundu sayılabilir; alıcı kendi kopyasını, gönderen tüm alıcıların onayından sonra kendi kopyasını kaldırır |
| WebRTC sinyalleri | İki dakikadan eski sinyaller okunmaz; yeni sinyal işlemlerinde eskiler temizlenir |
| Eşleme anahtarı | İki dakika geçerli ve tek kullanımlı; başarılı eşlemede silinir |
| Katalog ana sayfası | 15 dakika geçerli önbellek |
| Arama yanıtı | Beş dakika geçerli önbellek |
| Diğer katalog yanıtları | 24 saat geçerli önbellek |
| Katalog kayıtları | Başarılı önbellek yazımından sonra eski kayıtlar temizlenir; en yeni 500 kayıt korunur |
| Android video önbelleği | 128 MiB sınırında en az kullanılan parçalar çıkarılır |
| İzleme geçmişi ve dizi takibi | Kullanıcı kaldırana veya uygulama verisi temizlenene kadar yerel kalır; süreli otomatik silme yoktur |

Normal sohbet ile geçici anlık sohbet ayrı sistemlerdir. 128 MiB önbellek sınırı da kullanıcının özellikle başlattığı çevrimdışı indirmelerin sınırı değildir. İndirme yöneticisinin ayrı depolaması, kaydı ve kaldırma işlemi vardır.

Kaynak: `DATA-LIFECYCLE.md` içindeki dosya eşleştirmeleri. Bu anlatım uygulama kayıtlarını kapsar; sağlayıcının yedek ve günlük saklama politikası değildir.

## Hangi test araçlarını kullandık?

| Araç | Doğruladığı alan |
| :--- | :--- |
| Node.js test runner ve assert | Web mantığı, senkron, sohbet, altyazı ve oynatıcı politikaları |
| JUnit 4 ve Robolectric | Android davranışları, arayüz durumları, ses ve TV politikaları |
| Java testleri | Android SDK gerektirmeyen saf mantık ve kaynak seçimi |
| Playwright / Chromium | Menü, yerleşim, oda kontrolleri ve tarayıcı medya akışları |
| Python unittest | Emülatör yardımcıları, sürüm manifesti ve iş akışı kontrolleri |
| PostgreSQL SQL senaryoları | Yetki, üyelik, oda kapatma ve bağlı kayıtların temizliği |
| FFmpeg | Tekrarlanabilir test videosu ve ses girdisi hazırlama |
| NumPy + Mesa EGL / OpenGL ES | Shader hesabı, çizim planı ve doku doğruluğu |
| Yerel WebRTC test düzeneği | Sentetik ses/video aktarımı, geç katılma ve kaynak kapatma |
| Android Emulator / ADB | TV ve telefon açılışı, kumanda/navigasyon ve seçili kabul akışları |
| GitHub Actions | Seçili kontrollerin otomatik yürütülmesi ve test çıktılarının saklanması |

Android 3.9.6 notlarında **245 Android/Robolectric testinin geçtiği** kayıtlı. Bu, ilgili sürümün geçmiş sonucudur; portföy hazırlanırken yeni bir uygulama testi çalıştırılmış gibi gösterilmez.

Aynı sürümdeki bir 720p → 1080p telefon çizim planı 12 yerine sekiz geçiş kullanıyor; ara doku hesabı yaklaşık 111 MiB'den 84 MiB'ye iniyor. Bunlar işlem planı değerleri; fiziksel cihaz FPS veya ölçülmüş telefon belleği sonucu değil.

## Benzer uygulama ihtiyaçlarına göre neyi iyi çözüyor?

| Kullanıcı ihtiyacı | MAG TV yaklaşımı | Katkısı |
| :--- | :--- | :--- |
| Video açmanın yanında içerik bulmak | Keşif ve oynatıcı aynı ürün akışında | Daha bütünlüklü deneyim |
| Arkadaşlarla film seçmek | Adaylar ve oda içinde oylama | Karar sürecini görünür kılmak |
| Aynı anda izlemek | Zaman damgalı ortak durum ve senkron mantığı | Oynat/duraklat/ileri sar işlemlerini koordine etmek |
| Sohbet ederken içeriği görmek | Ayrı sohbet/katılımcı bölümü | Video alanını korumak |
| Geçici bir mesaj bırakmak | Kalıcı geçmişten ayrı anlık sohbet | Kısa iletişim için farklı bir veri ömrü |
| TV'de daha hafif çalışmak | TV'ye özel keskinleştirme ve daha sade kontrol politikası | Donanım bütçesine uygun işleme |
| Farklı ağlarda medya bağlantısı | Kimlik ve üyelik kontrollü TURN seçeneği | Doğrudan bağlantıya alternatif yol |

Burada belirli bir rakipten ölçülmüş üstünlük iddiası yoktur. Projenin güçlü tarafı; keşif, ortak karar, oda, oynatıcı ve cihaz uyarlamasını aynı deneyimde birleştirmesidir.

## Git ile ilişkisi ne?

Git kaynak kodunun sürüm geçmişini tutar. GitHub depoları ve seçili test/derleme akışlarını barındırır. Supabase çalışan uygulamanın backend'ini sağlar. Cloudflare TURN ise medya bağlantısına yardımcı olur. Birbirlerinden daha iyi olmaları değil, farklı ihtiyaçları birlikte çözmeleri söz konusudur.

## Kaynak ve doğrulama

İnceleme: **29 Kasım 2026**. Web kaynak anlık görüntüsü `e8fabfd81f03`, Android `986cfc1f95aa`. Dosya ve teknoloji eşleştirmeleri [mimari belgesinde](ARCHITECTURE.md), sonuçların kapsamı [test belgesinde](TESTING.md) yer alır.

Resmî açıklamalar: [Cloudflare TURN](https://developers.cloudflare.com/realtime/turn/generate-credentials/), [Supabase Edge Functions](https://supabase.com/docs/guides/functions), [Supabase Realtime yetkilendirme](https://supabase.com/docs/guides/realtime/authorization), [Git](https://git-scm.com/docs/git).
