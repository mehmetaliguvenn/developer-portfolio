**Türkçe** · [English](README.en.md)

# TekHak

Kendi bilgisayarında çalışan QR bilet ve etkinlik çekilişi uygulaması. Salon QR’ı katılım sayfasını açar. Katılımcı kendi biletiyle onay verir, asil çıkarsa ödülünü aynı ekrandan kabul eder. Süre dolduğunda veya kazanan vazgeçtiğinde aynı ödül sıradaki yedeğe geçer.

**Geliştiren Mehmet Ali Güven · Magüven Studio**

![TekHak yönetim paneli, temsili Topluluk Buluşması etkinliği](onizleme.webp)

## Windows’ta başlat

1. **TekHak-1.0.0-Windows-x64.zip** dosyasını tamamen ayıkla. **BASLAT.cmd** dosyasına çift tıkla. Python, SQLite ve QR kütüphaneleri pakete dahildir.
2. **Örnek etkinliği aç** ile 12 temsili kayıt üzerinde deneyebilir veya **Yeni etkinlik** ile boş başlayabilirsin.
3. Telefonları bilgisayarla aynı yerel ağa bağla. **Salon ve QR** bölümünde doğru Wi-Fi/Ethernet adresini seç ve QR’ı yansıt.
4. Sunucu penceresini açık tut. Panel ilk uygun bağlantı noktasını, varsayılan olarak 8765’i kullanır. Yönetim adresi CMD penceresinde de yazılıdır.

| Etkinlik adımı | TekHak’ta karşılığı |
| --- | --- |
| Doğrulanmış giriş | Elle kayıt, sütun eşlemeli CSV veya kaynak bazlı HTTP API |
| Kişisel bilet | QR görselinden okuma, kamera, kod girişi, kişiye özel bağlantı ve yazdırma |
| Katılımcı yönetimi | İsim, sabit kimlik, durum ve etiket filtreleri, bilet iptali |
| Çekiliş | Ayarlanabilir asil/yedek sayıları, farklı ödüller, sabitlenmiş onaylı havuz ve sunucuda tekrarsız rastgele seçim |
| Ödül takibi | Kabul, vazgeçme, her çağrı için zaman sınırı, sıralı yedek terfisi ve yedeklerin tükenmesi |
| Salon ve rapor | Kısaltılmış isimle çark veya liste, güncellenen sonuçlar, CSV raporları ve tam veritabanı yedeği |

## Teknik yapı

Python HTTP servisi yönetim, katılım ve entegrasyon uçlarını sunar. SQLite işlemleri katılımcı kimliğini, bilet eşleşmesini, çekilişi ve yedek atamasını birlikte korur. Aynı etkinliğe aynı sabit kişi kimliğiyle gelen farklı biletler tek kayda bağlanır. Katılımcının gerçek kimliğini ve farklı sağlayıcılardaki eşlemeyi organizatör belirler. Çekiliş uygun listeyi kaydeder ve işletim sisteminin rastgelelik kaynağını kullanır. Çark kaydedilen sonuçları gösterir.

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

Son komut resmi Windows çalışma paketini indirir, sabit SHA-256 değerini doğrular ve **dist/TekHak-1.0.0-Windows-x64.zip** dosyasını üretir. Çevrimdışı derleme için **--runtime DOSYA** kullan. Normal kullanım verileri **veri/** altında tutulur ve dağıtıma eklenmez. Yalnızca bu bilgisayarda dinlemek için **--local-only**, tarayıcıyı otomatik açmamak için **--no-browser** kullanılabilir.

İşlem geçmişinden etkinliklere ait tutarlı SQLite yedeği alınabilir. Sunucuyu kapatıp bu dosyayı **YEDEGI_GERI_YUKLE.cmd** üzerine bırak. Geri yükleme önceki dosyanın kopyasını alır. Tek etkinlik silme işlemi panelde etkinlik koduyla onaylanır.

Beş özgün ekran ve eski proje notları **tasarim/** klasöründedir. GDG Hatay görselleri bağımsız örnek senaryodur. Projenin lisans seçimi geliştiriciye aittir. Üçüncü taraf bildirimleri **lisanslar/** ve **calistirici/LICENSE.txt** altında bulunur.
