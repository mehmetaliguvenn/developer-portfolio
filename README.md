**Türkçe** · [English](README.en.md)

![Mehmet Ali Güven · Web, Android ve otomasyon](assets/portfolio-header.svg)

# Mehmet Ali Güven | Yazılım geliştirme portföyü

Web ve Android uygulamaları geliştiriyorum. Bilişim Güvenliği ön lisans öğrencisiyim. MAG TV’de bir kişinin filmi duraklatmasıyla diğer cihazların aynı sahnede durması üzerine çalıştım. Blade Agent AI’da ise bir emlak talebinin, ilk görüşme için gereken bilgilerle birlikte danışmana ulaşmasını sağladım. Freelance işlerimi **MAGUVEN Studio** adıyla yürütüyor, müşteriyle ilk görüşmeden sitenin yayına alınmasına kadar süreci üstleniyorum.

| Çalışma | İncelemek için |
| --- | --- |
| **Yeni proje · TekHak** · QR bilet doğrulama, tek katılım hakkı ve sıralı yedek çekilişi | [Projeyi incele ve çalıştır](projects/tekhak/README.md) |
| **MAG TV / NOVA SHARE** · Web, telefon ve TV’de birlikte izleme | [Web uygulaması](https://magtvnova.vercel.app/) · [Oda ekranı](projects/mag-tv/assets/web/03-watch-party.png) |
| **Blade Agent AI** · n8n, yapay zekâ ve CRM entegrasyonları | [İki dakikalık demo](https://youtu.be/IeyiYTnG1k8) |
| **MAGUVEN Studio** · Sektörel web tasarımı ve müşteri teslimi | [Stüdyo ve demolar](https://maguven.shop/tr/) · [M&A Çelik Yapı](https://macelikyapi.com/) |
| **Ludil** ve **MAG Launcher** · Cihazda çalışan uygulamalar | [Ludil kaynak kodu](https://github.com/bladeagent37-commits/Ludil) · [Launcher’ın dört görünümü](projects/mag-launcher/dort-tema.webp) |
| **Arama Defterim** ve **KANIT** · Kayıt güvenilirliği ve belge inceleme | [Kayıt testleri](projects/arama-defterim/README.md) · [Örnek inceleme raporu](projects/kanit/README.md) |

## MAG TV ve NOVA SHARE

MAG TV, web, Android telefon ve Android TV için geliştirdiğim bir medya oynatıcı. NOVA SHARE ile arkadaşlar aynı odada film önerip oy verebiliyor, seçtikleri filmi birlikte izleyebiliyor ve izlerken konuşabiliyor. Bu projede arayüzleri tasarladım, yerel Android oynatıcısını geliştirdim, oda verisini modelledim ve cihazların farklı hızlarda çalışmasından doğan senkronizasyon sorunlarını ele aldım.

### Tasarımdan çalışan arayüze

İlk görsel taslakları üç soru etrafında hazırladım. Kullanıcı ne izleyeceğini nasıl seçiyor? Odaya nasıl katılıyor? Film başladıktan sonra hangi kontroller elinin altında kalmalı? Bu taslaklardan ekran sırasını, ortak kartları ve oynatıcı kontrollerini çıkardım. Teknik yol haritasında önce keşif ve oynatmayı, ardından oda üyeliği, oylama ve senkronizasyonu ele aldım.

Masaüstünde film adaylarıyla oda sohbeti yan yana duruyor. Telefonda içeriğe yer açmak için oda işlemlerini ayrı bir ekrana taşıdım. TV’de ise kullanıcı ekranın karşısından hangi düğmenin seçili olduğunu görebilmeli ve yön tuşuyla sonraki kontrole ulaşabilmeli. Aynı işi üç cihaza uyarlarken hem yerleşim hem de gezinme biçimi değişti.

![NOVA SHARE’de oylanan film, diğer adaylar ve oda sohbeti](projects/mag-tv/assets/web/02-group-voting.png)

**Yeni tasarım · MAG TV 3.8**

![MAG TV 3.8 NOVA SHARE ekran paylaşımı ve oda sohbeti](projects/mag-tv/assets/web/nova-share-3-8-new-design.png)

[Telefonda oda kurma](projects/mag-tv/assets/mobile/04-nova-share.jpg) · [Web’de ortak oynatıcı](projects/mag-tv/assets/web/03-watch-party.png) · [Görüntü ayarları](projects/mag-tv/assets/web/04-enhancement.png)

### Hangi kod nerede çalışıyor?

| Katman | Kullandığım teknoloji ve görevi |
| --- | --- |
| Web | HTML ve CSS ekranları biçimlendiriyor. JavaScript modülleri gezinmeyi ve etkileşimi yönetiyor. `src/player.js` HLS.js ile yayını açıyor. `src/sync.js` oynatıcı konumunu odanın durumuyla karşılaştırıyor. Vite uygulamayı paketliyor, Node.js 24 derleme ve test araçlarını çalıştırıyor. |
| Android ve TV | Yerel ekranlar, WebView bağlantısı ve oynatıcı **Java 17** ile yazıldı. `MagPlayerActivity.java` Media3/ExoPlayer üzerinden oynatmayı yönetiyor. **Kotlin 2.2.10** ile yazdığım `MovieAudioProcessor.kt` ses örneklerini işliyor. |
| Görüntü işleme | C++17 ile yazılan yerel filtreler Android’e JNI üzerinden bağlanıyor. GLSL filtreleri grafik işlemcide çalışıyor. Hangi geçişlerin uygulanacağını cihazın görüntü profili belirliyor. |
| Backend | Supabase üzerinde **TypeScript Edge Functions** dış servis isteklerini yürütüyor. PostgreSQL’deki **SQL ve PL/pgSQL** fonksiyonları oda üyeliğini, oyları ve oynatma durumunu yönetiyor. Supabase Realtime, değişiklikleri katılımcılara bildiriyor. |

Web uygulamasının `src/` klasöründe 48 JavaScript ve 9 CSS dosyası var. Android’in ana `com/magtv/player` paketinde ise 89 Java ve bir Kotlin dosyası bulunuyor. Android içinde açılan web ekranı JavaScript çalıştırıyor. Kullanıcı yerel oynatıcıya geçtiğinde kontrol Java ve Media3 katmanına geçiyor.

### Bir oy verildiğinde veya film duraklatıldığında

Oda, üye, film seçimi ve oy tablolarını SQL migration dosyalarıyla kurdum. Supabase Auth her katılımcıya anonim oturumla bir kimlik veriyor. Tablolar özel bir şemada ve satır düzeyinde erişim denetimi (RLS) açık. Bir kullanıcı oy verdiğinde, çağırdığı veritabanı fonksiyonu (RPC) odaya üyeliğini kontrol ediyor. Benzersiz anahtar ve `ON CONFLICT` sayesinde aynı kişi aynı aday için fikrini değiştirirse önceki oyu güncelleniyor. Oy toplamı iki kez artmıyor.

Ortak oynatmada odanın konumu, zaman damgası ve oynatılıyor/duraklatıldı bilgisi birlikte tutuluyor. Realtime bir değişiklik bildirdiğinde istemci güncel oda durumunu alıyor. Web oynatıcı küçük zaman farklarını kısa bir hız ayarıyla kapatıyor. Fark büyüdüğünde doğru konuma atlayabiliyor. Böylece biraz geride kalan izleyicinin filmi her güncellemede kesilmiyor.

### Cloudflare ve Edge Functions hangi noktada kullanılıyor?

Katalog aramasında `nova-catalog` gelen isteğin yolunu, yöntemini ve boyutunu kontrol edip ortak arama servisine yönlendiriyor. Ses ve ekran paylaşımında ise iki cihaz önce WebRTC ile doğrudan bağlantı kurmayı deniyor. Ağ koşulları buna izin vermediğinde **Cloudflare TURN** medya trafiğini aktarıyor. `nova-turn`, oda üyeliğini denetledikten sonra Cloudflare’dan **10 dakika geçerli** bağlantı bilgileri istiyor. Kalıcı servis anahtarı sunucuda kalıyor.

Git kod değişikliklerinin geçmişini tutuyor. GitHub seçili test ve derleme işlerini çalıştırıyor. Vercel web uygulamasını sunuyor. Uygulama çalışırken kimin hangi odaya girebileceğini Supabase, sesin iki cihaz arasında hangi yoldan taşınacağını ise WebRTC ve gerektiğinde Cloudflare TURN üstleniyor.

### Veri nerede tutuluyor, ne zaman siliniyor?

| Veri | Uygulamadaki davranış |
| --- | --- |
| Oda ve normal sohbet | Yeni mesaj yazıldığında son **200 mesaj** tutuluyor. Ev sahibi odayı herkes için kapattığında PostgreSQL, `ON DELETE CASCADE` ile üyeler, mesajlar ve oylar dahil bağlı kayıtları aynı işlemde siliyor. |
| Süresi dolan oda | Varsayılan **8 saat** sonunda erişim kapanıyor. Süresi bir saatten fazla geçmiş odaların fiziksel temizliği, bir sonraki oda oluşturma isteğinde gerçekleşiyor. |
| Geçici mesaj ve eşleme | Anlık mesaj WebRTC ile iletiliyor. Cihaz belleğinde en fazla **3 dakika** kalıyor ve okuma onayıyla daha erken temizlenebiliyor. Cihaz eşleme kodu **2 dakika** geçerli ve tek kullanımlık. |
| Önbellek ve indirme | Arama sonuçları **5 dakika** kullanılabiliyor. Android’de **128 MiB** medya önbelleği dolduğunda en uzun süredir kullanılmayan parçalar çıkarılıyor. Kullanıcının çevrimdışı indirdiği içerikler ayrı tutuluyor ve İndirmeler ekranından kaldırılabiliyor. |

### Performans sorununu nasıl inceledim?

Telefonda iyi görünen bir filtre zinciri TV’de oynatmayı zorlaştırabiliyordu. Telefonun Dengeli modunda FSRCNNX ile görüntü büyütmeyi korudum. TV’de hafif keskinleştirmeyi seçtim. Android 3.9.6’daki bir 720p → 1080p telefon örneğinde çizim planı **12 geçişten 8’e** indi. Ara dokular için hesaplanan alan yaklaşık **111 MiB’den 84 MiB’ye** düştü. Bu sayılar çizim planından geliyor. Fiziksel cihazdaki FPS ve bellek kullanımı ayrıca ölçülmeli.

Açılıştaki takılmayı incelerken ana ekranın ve menünün kaç kez yeniden oluşturulduğuna da baktım. Sürümün Chromium karşılaştırmasında ilk ekran üç yerine iki kez, alt menü iki yerine bir kez oluşturuldu. **3.9.6 sürüm raporunda 245 Android/Robolectric testi geçti.** Kapsamda eski görüntü ayarının yeni sürüme taşınması, TV’de kaynak açılışı ve yeniden deneme var. Web mantığını Node.js, tarayıcı akışlarını Playwright, Android davranışlarını JUnit ve Robolectric ile sınadım. SQL testleri de ev sahibinin kapattığı odanın verileri silinirken başka bir odanın korunduğunu denetliyor.

## Projelerim

### Blade Agent AI | Gayrimenkulde n8n otomasyonu

Bir emlak danışmanına “Evimi üç ay içinde satmak istiyorum” mesajı geldiğinde, hem amaç hem de zamanlama o cümlenin içinde. Bu bilgilerin forma, CRM’e ve ekip mesajına tekrar yazılmasını azaltmak için beş kişilik ekipte talep formu, yönetim paneli ve entegrasyon akışını geliştirdim. Geliştirme, test ve yayına alma süreçlerini yönettim.

Next.js formundan gelen talep webhook ile **n8n** akışına giriyor. Claude API mesajda belirtilen alım/satım niyetini, aciliyeti, bütçeyi ve zamanlamayı çıkarıyor. n8n bu bilgileri CRM alanlarına eşliyor, kaydı güncelliyor ve ekibe Slack veya e-posta üzerinden özet gönderiyor. HubSpot, Salesforce ve Follow Up Boss için ayrı entegrasyon senaryoları geliştirdim. Örnekte danışman ilk aramadan önce karşısında bir satıcı olduğunu ve hedef sürenin üç ay olduğunu görebiliyor. Ürün tarafında Next.js, Supabase ve Vercel kullandım. [Ürün](https://bladeagentai.com/tr) · [İki dakikalık demo](https://youtu.be/IeyiYTnG1k8)

### MAGUVEN Studio | Freelance web tasarımı ve geliştirme

Tadilat, dekorasyon, cam balkon ve PVC doğrama firmaları için mobil uyumlu siteler geliştiriyorum. İlk görüşmede firmanın öne çıkarmak istediği hizmeti, elindeki proje fotoğraflarını ve müşterinin nasıl keşif ya da teklif isteyeceğini netleştiriyorum. Sonra bunu sayfa sırasına dönüştürüyorum. Bir tadilat sitesinde bitmiş bir banyonun önceki hâliyle karşılaştırılması önemli. Pencere firmasında ise ziyaretçi önce sistemleri karşılaştırıp ölçü talebine geçmek istiyor.

Stüdyo için sektörlere özel hizmet sayfaları hazırladım. Sayfa başlıkları, açıklamalar, iç bağlantılar ve XML site haritasını bu hizmetlere göre düzenledim. GitHub’daki üretim dalından **Cloudflare Workers Builds** ile yayın alınıyor. [Stüdyo sitesi](https://maguven.shop/tr/) · [Teslim edilen siteler](https://maguven.shop/tr/canli-siteler/)

#### M&A Çelik Yapı Dekorasyon | Müşteri teslimi

Ankara Keçiören’deki firmanın tadilat işlerini, ziyaretçinin kendi ihtiyacıyla eşleştirebileceği bir siteye dönüştürdüm. Ana sayfada önce/sonra karşılaştırmaları, projeler sayfasında fotoğraf ve videolar, her iki akışta da firmaya ulaşmak için WhatsApp bağlantısı var. Bir ziyaretçi telefondan banyo dönüşümünü inceleyip aynı oturumda keşif görüşmesine geçebiliyor.

Siteyi HTML, CSS ve JavaScript ile geliştirdim. Yorum özetlerini ayrı JSON dosyasında tutarak içerik güncellemelerini ekran tasarımından ayırdım. Proje ve konum sayfalarının başlıklarını, iç bağlantıları ve site haritasını firmanın Ankara’daki hizmet alanına göre düzenledim. Site özel alan adında **Cloudflare Pages** üzerinden sunuluyor. [Müşteri sitesi](https://macelikyapi.com/) · [Proje galerisi](https://macelikyapi.com/projeler/)

#### Dört sektörel tasarım demosu

| Demo | Ziyaretçinin çözmek istediği iş |
| --- | --- |
| [Forma Tadilat](https://maguven.shop/tr/demos/tadilat/) | Banyo ve mutfak dönüşümlerini önce/sonra örnekleriyle karşılaştırıp keşif talebine geçmek. |
| [Eksen Cam & PVC](https://maguven.shop/tr/demos/cam-balkon/) | Sürme ve katlanır cam balkon ile PVC örneklerini inceleyip ölçü talebi oluşturmak. |
| [Kavora Yapı](https://maguven.shop/tr/demos/kavora-yapi/) | Konut ve ofis yenilemelerini ayrı proje sayfalarından ve katalogdan incelemek. |
| [Dorven Pencere](https://maguven.shop/tr/demos/dorven-pencere/) | PVC kapı, pencere ve sürme sistemleri arasında ürün sayfaları, seçim rehberleri ve uygulama örnekleriyle karar vermek. |

### Ludil | Çevrimdışı oyun altyazısı çevirisi

Oyunda İngilizce altyazı birkaç saniye görünüyorsa oyuncunun metni kopyalayıp çevirmeye vakti kalmıyor. Ludil’de oyuncu ekrandaki altyazı bölgesini seçiyor. OCR bu alandaki yazıyı okuyor, cihazdaki ONNX modeli metni Türkçeye çeviriyor ve sonuç oyunun üzerinde görünüyor. Windows tarafında C#/.NET, Android ve Android TV tarafında Java kullandım.

Altyazı değişirken eski çevirinin ekranda kalması ve çeviri katmanının OCR tarafından yeniden okunması iki ayrı hata kaynağıydı. Testlerde altyazının kaybolup yeniden gelmesini, üst katmanın okuma alanından çıkarılmasını ve C# göndericiyle Java TV alıcısının Türkçe karakter taşımasını kontrol ettim. **v0.3.0** yayımlanmış önizleme sürümü. Menü çevirileri v0.4.0 geliştirme çalışmasında yer alıyor. [Kaynak kod ve Türkçe tanıtım](https://github.com/bladeagent37-commits/Ludil/blob/main/README.tr.md) · [İndirilebilir sürüm](https://github.com/bladeagent37-commits/Ludil/releases/tag/v0.3.0) · [Test raporu](https://github.com/bladeagent37-commits/Ludil/blob/main/docs/TESTLER.md)

### MAG Launcher | Kumandayla kullanılan Android TV ana ekranı

Android TV ve Google TV için favori uygulamaları, kişisel izleme listesini ve içerik keşfini bir araya getiren bir ana ekran geliştirdim. Kumandada OK tuşuna uzun basarak uygulamayı favoriye almak mümkün. Kotlin ve Jetpack Compose ile dört görünüm hazırladım. Tema uygulama yeniden başlamadan değişiyor. Favori sırası ve kişisel liste cihazdaki DataStore’da korunuyor.

Bir tema değişikliğinin gezinmeyi bozup bozmadığını görmek için çalışan Compose arayüzünü Robolectric ile çizdirip yön tuşu olaylarıyla kullandım. Test ilk görünen kartların dışına ilerliyor ve seçilen içeriğin detayını açıyor. 1.0.0 sürüm raporunda **20 yerel JVM testi** geçti. Bağlantıdaki dört ekran bu arayüz testinden alındı. [Dört temayı karşılaştır](projects/mag-launcher/dort-tema.webp)

### Arama Defterim | Çevrimdışı görüşme takibi

Freelance çalışırken hangi işletmeyle görüştüğümü, yanıtını ve sonraki adımı takip etmek için bir masaüstü aracı geliştirdim. Temel beklenti, “Kaydet” dediğimde görüşme notunun diskte olmasıydı. Tarayıcı arayüzünü yerel bir Python servisine bağladım. Kayıtlar uygulama klasöründeki JSON dosyasında tutuluyor ve program yeniden açıldığında oradan okunuyor.

Servis önce geçici dosyaya yazıyor, işlem tamamlanınca asıl dosyayı değiştiriyor. İki sekme aynı kaydı düzenlerse eski sürümden gelen yazma isteği reddediliyor. Disk dolu hatasını canlandırdığım testte önceki dosya korundu ve işlem başarısız olarak bildirildi. Sentetik kayıtlarla çalıştırılan **7 testin tamamı geçti**. [Senaryolar ve sonuçlar](projects/arama-defterim/README.md)

### KANIT | Belge incelemesi için araştırma taslağı

Bir başvuruyu inceleyen kişinin “Bu şartın karşılığı hangi sayfada?” sorusuna yanıt bulması için bir ön kontrol yöntemi tasarladım. Önerim, çağrıdan her şartı sayfasıyla çıkarmak, başvuruda ilgili kanıtı bulmak ve sonucu gerekçesiyle göstermek. Örneğin teslim ayı açıkça yazılmışken sorumlu kişi belirsizse, rapor bu iki bulguyu ayrı sunuyor.

v0.5 araştırma taslağında elle inceleme, kural tabanlı bir yöntem ve önerilen yaklaşımı aynı sentetik belgeler üzerinde karşılaştıracak bir deney planı hazırladım. Bu aşamadaki çıktı, yöntem tasarımı ve değerlendirme planı. [Temsili şart–kanıt raporu](projects/kanit/README.md)
