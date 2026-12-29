**Türkçe** · [English](README.en.md)

# ![Mehmet Ali Güven · Web, Android ve otomasyon](assets/portfolio-header.svg)

Web ve Android uygulamaları geliştiriyorum. Bilişim Güvenliği ön lisans öğrencisiyim. **MAGÜVEN Studio** adıyla işletmeler için web siteleri tasarlıyor ve yayına alıyorum.

[**MAG TV ekranları**](projects/mag-tv/README.md) · [TekHak kaynak kodu](projects/tekhak/README.md) · [Blade Agent AI demosu](https://youtu.be/IeyiYTnG1k8) · [Yayımladığım siteler](https://maguven.shop/tr/canli-siteler/)

## MAG TV · Birlikte izlemenin yeni yüzü

**Web 4.2.0 · Android / Android TV 4.2** — NOVA Orbit & NOVA Alignment

| Web · NOVA Orbit | Android TV · NOVA Alignment |
| :---: | :---: |
| [![MAG TV Web 4.2.0 — katalog](projects/mag-tv/assets/v4.2/web-home.webp)](projects/mag-tv/README.md) | [![MAG TV Android TV 4.2 — katalog](projects/mag-tv/assets/v4.2/android-tv-home.webp)](projects/mag-tv/README.md) |

**NOVA SHARE**, arkadaşlarla film seçip aynı anda izlemek, sohbet etmek ve ekran paylaşmak için geliştirdiğim deneyim. 4.2 güncellemesinde web arayüzünü kristal mavi NOVA Orbit tasarımı, Android arayüzünü ise canlı kozmik arka plan, daha tutarlı kart hizası ve dengeli oynatıcı yerleşimiyle yeniledim.

Web’de tam ekran oynatıcı kontrolleri boşta otomatik gizleniyor ve fare hareketiyle yeniden görünüyor; oynatma tuşları ortada, oda araçları sağda. Android telefon ve TV’de altyazılar görünür video alanına göre konumlanıyor, oynatıcı kontrolleri simetrik yerleşiyor ve kumanda/dokunma gezinmesi korunuyor.

**Media3 / ExoPlayer · Java ve Kotlin · JavaScript / Vite · WebRTC · PostgreSQL / Supabase**

[**4.2 ekranları ve sürüm değişiklikleri**](projects/mag-tv/README.md) · [Web uygulamasını aç](https://firstatkoru.vercel.app/) · [NOVA SHARE odası](projects/mag-tv/assets/v4.2/web-nova-share.webp) · [Telefon tarayıcısı](projects/mag-tv/assets/v4.2/web-mobile.webp) · [Android telefon](projects/mag-tv/assets/v4.2/android-mobile-home.webp) · [Android TV diziler](projects/mag-tv/assets/v4.2/android-tv-series.webp)

## Diğer projeler

### TekHak · QR bilet ve etkinlik çekilişi

Bir biletin çekilişe yalnızca bir kez katılmasını sağlayan yerel bir uygulama geliştirdim. Katılımcı telefondan biletini doğruluyor. Kazanan ödülü reddederse veya süresinde yanıt vermezse sıra o ödülün ilk uygun yedeğine geçiyor.

**Python · SQLite · JavaScript** &nbsp; [Kurulum ve demo](projects/tekhak/README.md) · [Kaynak kodu](projects/tekhak/uygulama/) · [Testler](projects/tekhak/testler/)

### Blade Agent AI · Emlak taleplerini CRM’e aktarma

Beş kişilik ekipte talep formunu, yönetim panelini ve entegrasyonları geliştirdim. Test ve yayına alma süreçlerini yönettim. Örneğin “Evimi üç ay içinde satmak istiyorum” mesajından satış niyetini ve hedef süreyi çıkarıp danışmanın ilk görüşmeden önce görebileceği alanlara aktardım.

Next.js formunu **n8n** ve Claude API’ye bağladım. HubSpot, Salesforce ve Follow Up Boss için ayrı kayıt akışları kurdum. Ekip, talebin özetini Slack veya e-posta üzerinden alabiliyor.

[İki dakikalık demo](https://youtu.be/IeyiYTnG1k8) · [Ürün sayfası](https://bladeagentai.com/tr)

### MAGÜVEN Studio · Müşteriye teslim ettiğim web siteleri

İlk görüşmeden alan adıyla yayına kadar süreci yürütüyorum. **M&A Çelik Yapı Dekorasyon** için ziyaretçinin tadilat öncesi ve sonrasını karşılaştırabileceği bir alan hazırladım. Proje galerisinden WhatsApp ile keşif talebine ulaşılabiliyor.

Siteyi HTML, CSS ve JavaScript ile geliştirip Cloudflare Pages üzerinde yayımladım. Yorumları ayrı bir JSON dosyasında tuttum. Sayfa başlıklarını, iç bağlantıları ve XML site haritasını firmanın Ankara’daki hizmetlerine göre düzenledim.

[Müşteri sitesi](https://macelikyapi.com/) · [Proje galerisi](https://macelikyapi.com/projeler/) · [Stüdyo](https://maguven.shop/tr/) · [Canlı siteler](https://maguven.shop/tr/canli-siteler/)

<details>
<summary>Dört sektörel tasarım demosu</summary>

| Demo | Ziyaretçinin yapabildiği işlem |
| --- | --- |
| [Forma Tadilat](https://maguven.shop/tr/demos/tadilat/) | Banyo ve mutfak dönüşümlerini karşılaştırıp keşif istemek |
| [Eksen Cam & PVC](https://maguven.shop/tr/demos/cam-balkon/) | Cam balkon sistemlerini inceleyip ölçü talebi oluşturmak |
| [Kavora Yapı](https://maguven.shop/tr/demos/kavora-yapi/) | Konut ve ofis yenilemelerini katalogda incelemek |
| [Dorven Pencere](https://maguven.shop/tr/demos/dorven-pencere/) | Kapı ve pencere sistemlerini seçim rehberiyle karşılaştırmak |

</details>

### Ludil · Çevrimdışı oyun altyazısı çevirisi

Oyuncunun seçtiği ekran bölgesini OCR ile okuyup İngilizce altyazıyı cihazdaki ONNX modeliyle Türkçeye çeviren bir uygulama geliştirdim. Çevirinin tekrar taranmasını önlemek için sonuç katmanını okuma alanından çıkardım. Windows’taki C# göndericisi ile Android TV’deki Java alıcısı arasında Türkçe karakter aktarımını test ettim.

[Kaynak kodu](https://github.com/bladeagent37-commits/Ludil/blob/main/README.tr.md) · [v0.3.0 önizlemesi](https://github.com/bladeagent37-commits/Ludil/releases/tag/v0.3.0) · [Test raporu](https://github.com/bladeagent37-commits/Ludil/blob/main/docs/TESTLER.md)

### MAG Launcher · Android TV ana ekranı

Kotlin ve Jetpack Compose ile kumandadan yönetilen dört ana ekran tasarladım. Kullanıcı temayı uygulamayı yeniden başlatmadan değiştirebiliyor. Favori sırasını ve izleme listesini DataStore’da sakladım. Robolectric testlerinde yön tuşlarıyla ilk ekranın dışındaki bir karta ulaşıp içeriğin açıldığını doğruladım.

[Dört temayı karşılaştır](projects/mag-launcher/dort-tema.webp)

### Arama Defterim · Çevrimdışı görüşme takibi

Müşteri görüşmelerimi ve sonraki adımları takip etmek için tarayıcı arayüzünü yerel bir Python servisine bağladım. İki sekme aynı kaydı düzenlediğinde eski sürümün yeni notu ezmesini engelledim. Disk dolduğunda önceki dosyanın korunduğunu da test ettim.

[Yedi kayıt senaryosu ve sonuçları](projects/arama-defterim/README.md)

### KANIT · Belge inceleme araştırması

Başvuru şartlarını ilgili kanıtın bulunduğu sayfayla eşleştiren bir ön inceleme yöntemi tasarladım. Araştırma taslağında elle incelemeyi, kural tabanlı bir yöntemi ve önerdiğim yaklaşımı aynı örnek belgeler üzerinde karşılaştıracak bir deney planladım.

[Örnek şart ve kanıt raporu](projects/kanit/README.md)
