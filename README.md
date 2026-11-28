**Türkçe** · [English](README.en.md)

![Mehmet Ali Güven · Web, Android ve otomasyon](assets/portfolio-header.svg)

Web ve Android uygulamaları geliştiriyorum. MAG TV’de bir arkadaş grubunun aynı filmi birlikte seçip izlemesi, Blade Agent AI’da ise bir emlak danışmanının gelen talebi doğru bilgilerle devralması üzerine çalıştım.

## MAG TV · Birlikte ne izleyelim?

NOVA SHARE’de arkadaşlar odaya film önerip oy veriyor. İzlerken biri filmi duraklatınca diğerlerinin oynatıcısı da aynı noktada duruyor. Yol haritasını bu iki an üzerine kurdum. Önce ekran taslaklarıyla seçim ve izleme akışını belirledim. Ardından web’de adayları ve oyları yan yana gösterdim, telefonda oda kontrollerini dokunmaya, TV’de gezinmeyi kumandanın yön tuşlarına uyarladım.

![NOVA SHARE’de bir film önerisi, oylama ve oda sohbeti](projects/mag-tv/assets/web/02-group-voting.png)

### Hangi kod nerede çalışıyor?

| Katman | Uygulamada ne yapıyor? |
| --- | --- |
| Web | Ekranlar HTML ve CSS, etkileşimler JavaScript. `src/player.js` tarayıcıda HLS.js ile yayını oynatıyor. Vite uygulamayı paketliyor. |
| Android ve TV | Yerel oynatıcıyı Java 17 ve Media3/ExoPlayer ile geliştirdim. `MagPlayerActivity.java` oynatmayı yönetiyor. Kotlin 2.2.10 ile yazılan `MovieAudioProcessor.kt` ses örneklerini işliyor. |
| Backend | Supabase Auth oda işlemlerinde kullanıcıyı tanımlıyor. PostgreSQL’deki SQL ve PL/pgSQL fonksiyonları üyeliği denetleyip oyları kaydediyor. TypeScript Edge Functions katalog aramalarını ve sesli bağlantı için geçici erişim bilgilerini yönetiyor. |
| Ses ve ekran paylaşımı | WebRTC önce cihazlar arasında doğrudan bağlantı kurmayı deniyor. Ağ buna izin vermediğinde Cloudflare TURN ses veya ekran paylaşımı trafiğini aktarıyor. |

**Görüntü işleme.** Telefonda Dengeli modda görüntüyü FSRCNNX ile büyüttüm. TV’de işlem yükünü düşük tutmak için hafif keskinleştirmeyi seçtim. Android 3.9.6 sürüm raporu, 245 Android/Robolectric testinin geçtiğini kaydediyor.

<details>
<summary>Veri ömrü, kaynak kod ve testler</summary>

- **Oda ve sohbet.** Supabase Realtime değişikliği bildiriyor, katılımcı uygulamaları güncel oda durumunu sunucudan alıyor. Normal sohbette yeni mesaj geldikçe en son 200 kayıt tutuluyor. Ev sahibi odayı herkes için kapatınca PostgreSQL, bağlı mesajları ve oyları aynı işlemde siliyor (`ON DELETE CASCADE`). Varsayılan sekiz saat dolunca erişim kapanıyor. Süresi bir saatten fazla geçmiş odalar sonraki oda oluşturma isteğinde temizleniyor. Geçici mesajlar ise cihaz belleğinde en fazla üç dakika kalıyor.
- **Kaynak kod.** Web uygulamasının `src/` klasöründe 48 JavaScript ve 9 CSS dosyası var. Android’in ana `com/magtv/player` paketinde 89 Java ve 1 Kotlin dosyası bulunuyor. Yerel görüntü filtrelerinde C++17, grafik işlemcide çalışan filtrelerde GLSL kullanılıyor.
- **Doğrulama.** Web mantığını Node.js 24 testleriyle, tarayıcı akışlarını Playwright ile kontrol ettim. Android tarafında JUnit ve Robolectric, oda kapatma ve veri temizliği için SQL işlem testleri kullandım. Git değişiklik geçmişini, GitHub Actions ise seçili test ve derleme adımlarını yönetiyor.

</details>

<details>
<summary>Ortak izleme odasını ve Android ekranını gör</summary>

![Web’de ortak oynatıcı ve sohbet paneli](projects/mag-tv/assets/web/03-watch-party.png)

<img src="projects/mag-tv/assets/mobile/04-nova-share.jpg" width="250" alt="Android’de arkadaşlarla izlemek için oda açma ekranı">

</details>

## Projelerim

### Blade Agent AI · n8n ile emlak talebi takibi

Bir formda “Evimi üç ay içinde satmak istiyorum” yazdığında, danışman aramadan önce hem amacı hem de takvimi görebiliyor. n8n’de kurduğum akış, formu webhook ile alıyor. Claude API mesajdan alım veya satım niyetini, aciliyeti, bütçeyi ve zamanlamayı çıkarıyor. Akış bu bilgileri CRM alanlarına eşleyip kaydı güncelliyor, ardından ekibe Slack veya e-posta ile özet gönderiyor. HubSpot, Salesforce ve Follow Up Boss için entegrasyon senaryoları geliştirdim. [Ürün tanıtımı](https://bladeagentai.com/tr)

### Ludil · Çevrimdışı oyun altyazısı çevirisi

Windows, Android ve Android TV için geliştirdiğim açık kaynaklı Ludil, oyuncunun seçtiği altyazı alanındaki İngilizce metni OCR ile okuyor. Yerel model metni Türkçeye çeviriyor ve çeviri oyunun üzerinde görünüyor. Yayımlanan önizleme sürümünde bu işlem cihazda gerçekleşiyor. [GitHub’da proje ve indirmeler](https://github.com/bladeagent37-commits/Ludil/blob/main/README.tr.md)
