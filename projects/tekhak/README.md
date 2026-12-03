**Türkçe** · [English](README.en.md)

# TekHak

Kendi bilgisayarında çalışan QR bilet ve etkinlik çekilişi uygulaması. Salon QR’ı katılım sayfasını açar. Katılımcı kendi biletiyle onay verir, asil çıkarsa ödülünü aynı ekrandan kabul eder. Süre dolduğunda veya kazanan vazgeçtiğinde aynı ödül sıradaki yedeğe geçer.

**Geliştiren Mehmet Ali Güven · Magüven Studio**

## Windows’ta başlat

1. **TekHak-0.2.0-Windows-x64.zip** dosyasını tamamen ayıkla ve **BASLAT.cmd** dosyasına çift tıkla. Python, SQLite ve QR kütüphaneleri pakete dahildir.
2. **Demo aç** ile hazır bir etkinlik aç. **Ad soyadla katıl** düğmesinden deneme biletini al. **Tekrar katılmayı dene** ile aynı biletin tek hak verdiğini gör. **Örnek bilet ve QR** üzerinden kamera ve kod seçeneklerini de kullanabilirsin.
3. **Ödülleri düzenle** bölümünde her hediyenin adını ve kişi sayısını yaz. Demo hazır 1 ve 5 kişilik iki ödülle açılır. Daha büyük kontenjanlar için **Örnek kişi ekle** düğmesi havuzdaki eksiği tamamlar.
4. **Çekilişi başlat** ile çarkı döndür. Her ödülün asil ve yedek listesi çarkın yanında görünür. **Asilin vazgeçmesini dene** ile o ödülde sıranın ilk uygun yedeğe geçmesini izle.

## Kendi etkinliğini çalıştır

**Yeni etkinlik** ile başla. Katılımcılar bölümünden kayıt ekle, bir CSV yükle veya giriş sistemini API ile bağla. Kişilerin biletleri doğrulanınca katılımı açıp kapatabilir ve çekilişi başlatabilirsin.

Telefonları bilgisayarla aynı yerel ağa bağla. **Salon ve QR** bölümünde bilgisayarın ağ adresini seç. Telefonun kamera uygulaması salon QR’ını açar. Tarayıcı içindeki canlı tarama desteklenen tarayıcılarda localhost veya güvenli HTTPS adresi ister. Yerel HTTP adresinden telefonda **Kamerayla çek**, **QR görseli seç** ya da kişisel kodu kullan. [Tarayıcı kamera gereksinimleri](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)

Sunucu penceresini etkinlik boyunca açık tut. Panel ilk uygun bağlantı noktasını kullanır. Varsayılan adres CMD’de gösterilen `http://127.0.0.1:8765/yonetim` olur.

| Etkinlik adımı | TekHak’ta karşılığı |
| --- | --- |
| Doğrulanmış giriş | Elle kayıt, sütun eşlemeli CSV veya kaynak bazlı HTTP API |
| Kişisel bilet | QR görselinden okuma, kamera, kod girişi, kişiye özel bağlantı ve yazdırma |
| Katılımcı yönetimi | İsim, sabit kimlik, durum ve etiket filtreleri, bilet iptali |
| Çekiliş | Ödül başına ayarlanabilen kontenjan, kontenjan kadar asil ve yedek, sabitlenmiş havuz ve tekrarsız rastgele seçim |
| Ödül takibi | Kabul, vazgeçme, her çağrı için zaman sınırı ve ödüle özel yedek sırası |
| Salon ve rapor | Kısaltılmış isimle çark veya liste, güncellenen sonuçlar, CSV raporları ve tam veritabanı yedeği |

## Teknik yapı

Python HTTP servisi yönetim, katılım ve entegrasyon uçlarını sunar. SQLite işlemleri katılımcı kimliğini, bilet eşleşmesini, çekilişi ve yedek atamasını birlikte korur. Aynı etkinliğe aynı sabit kişi kimliğiyle gelen farklı biletler tek kayda bağlanır. Katılımcının gerçek kimliğini ve farklı sağlayıcılardaki eşlemeyi organizatör belirler. Çekiliş uygun listeyi kaydeder ve işletim sisteminin rastgelelik kaynağını kullanır. Hareketli çark bu listeyi kullanır ve sunucunun seçtiği asil katılımcıda durur.

Örneğin 100 kişilik ödül için 100 asil ve 100 yedek ayrılır. Bir kişi aynı etkinlik çekilişinde bir kez seçilebilir. Çekiliş için tüm ödüllere yetecek sayıda onaylı kayıt gerekir. Tek etkinlikte toplam hediye kontenjanı 200 kişiye kadar ayarlanabilir.

HTML, JavaScript, CSS ve QR araçları paketten yüklenir. Yönetim yalnızca sunucu bilgisayarında açılır. Katılım ve salon sayfaları güvenilen yerel ağda HTTP üzerinden çalışır. Sekmeler kapansa bile açık sunucu ödül sürelerini işler. Bilgisayar kapanırsa süresi geçen çağrılar sunucu yeniden açıldığında işlenir. Katılımcı ödül haberini kişisel bilet sayfasından takip eder.

## Kendi sistemine bağla

Her bilet kaynağına ad, otomatik etiketler ve ayrı API anahtarı verilebilir. Kurallar QR içeriğinin tamamını, belirli önekten sonraki metni veya URL içindeki bir parametreyi okuyabilir. [Entegrasyon kılavuzu](ENTEGRASYON.md) · [Örnek CSV](ornekler/katilimcilar.csv) · [Çalıştırılabilir API örneği](ornekler/giris_bildir.py)

## Geliştirme, paketleme ve veri

Python 3.10+ ile kaynak klasöründe aşağıdaki komutlar kullanılabilir.

```shell
python uygulama/server.py
python -m unittest discover -s testler -v
python paketle.py
```

Son komut resmi Windows çalışma paketini indirir, sabit SHA-256 değerini doğrular ve **dist/TekHak-0.2.0-Windows-x64.zip** dosyasını üretir. Çevrimdışı derleme için **--runtime DOSYA** kullan. Normal kullanım verileri **veri/** altında tutulur ve dağıtıma eklenmez. Yalnızca bu bilgisayarda dinlemek için **--local-only**, tarayıcıyı otomatik açmamak için **--no-browser** kullanılabilir.

İşlem geçmişinden etkinliklere ait SQLite yedeği alınabilir. Sunucuyu kapatıp bu dosyayı **YEDEGI_GERI_YUKLE.cmd** üzerine bırak. Önceki sürümün yedeği de içe alınabilir. Eski etkinlikte ödül başına kontenjan açmak için **Ödülleri düzenle → Ödül başına kontenjan kullan** seçeneğini kullan. Kesinleşmiş çekilişler kendi kurallarıyla görüntülenir.

Beş özgün ekran ve eski proje notları **tasarim/** klasöründedir. GDG Hatay görselleri bağımsız örnek senaryodur. Projenin lisans seçimi geliştiriciye aittir. Üçüncü taraf bildirimleri **lisanslar/** ve **calistirici/LICENSE.txt** altında bulunur.
