# Bilet veya QR sistemini TekHak’a bağlama

Panelde **Entegrasyonlar → Kaynak ekle** seç. Kaynağa kendi sisteminin adını ver, otomatik etiketlerini ekle ve QR okuma kuralını belirle.

| Kural | Ayar | Örnek QR | Gönderilecek bilet |
| --- | --- | --- | --- |
| Tam içerik | Ek ayar gerekmez | ACME-4785 | ACME-4785 |
| Önek | ACME: | ACME:4785 | ACME:4785 veya 4785 |
| URL parametresi | ticket | https://bilet.example/giris?ticket=K-4785 | Tam URL veya K-4785 |

QR içeriği kayıtlı kişisel biletle eşleşmelidir. Gerçek etkinlikte tahmin edilmesi güç kişisel kodlar kullan. Ortak salon QR’ı etkinliği açar. Bileti üreten sistem aynı kişiye ait farklı biletleri aynı **external_id** ile göndermelidir.

## Doğrulanmış girişi gönder

**POST /api/v1/checkins/{etkinlik_kodu}/{kaynak_id}**

Paneldeki tam URL’yi kopyala. **Authorization** üstbilgisi **Bearer ANAHTAR**, **Content-Type** ise **application/json** olmalı. Anahtar yalnızca oluşturulduğunda veya yenilendiğinde görünür. Kendi sisteminin sunucusunda sakla.

```json
{"external_id":"uye-104","name":"Deniz Örnek","ticket":"BILET-104","tags":["Atölye"]}
```

| Alan | Anlamı |
| --- | --- |
| external_id | Zorunlu, etkinlik içinde sabit kişi kimliği |
| name | Zorunlu, görünen ad |
| ticket | İsteğe bağlı harici bilet. Boşsa panelden TekHak kişisel bileti verilir |
| tags | İsteğe bağlı dizi veya virgül, noktalı virgül, dik çizgiyle ayrılan metin. Kaynak etiketleriyle birleşir |

Başarılı cevap **200** ve **id, external_id, created, status** alanlarını içerir. Aynı giriş tekrarında **created** false olur. Var olan kişinin adı ve katılım kararı korunur. Başlangıç durumu **pending** olur. Katılımcı biletini doğruladıktan sonra kendi kararını verir. Hatalarda JSON içinde **error** açıklaması gelir. **400** geçersiz veri, **401** anahtar hatası, **403** kapalı kaynak, **404** bulunamayan kaynak ve **409** kayıt çakışması veya kapanmış etkinlik anlamına gelir.

Organizatörler farklı bilet sistemlerini bu sözleşmeye uyarlayabilir. Gönderici uygulama kimliği doğrular ve etkinlik boyunca aynı kişiyi aynı `external_id` ile eşler. İlk denemede **Örnek bilet ve QR** ile hazır bir kayıt kullanabilir ya da kendi etkinliğine örnek istemciyle doğrulanmış bir giriş gönderebilirsin.

### Windows CMD örneği

TekHak klasöründe gerçek URL’yi ve anahtarı ayarlayıp örnek istemciyi çalıştır.

```bat
set "TEKHAK_URL=http://127.0.0.1:8765/api/v1/checkins/ETKINLIK/KAYNAK_ID"
set "TEKHAK_KEY=PANELDEKI_ANAHTAR"
calistirici\python.exe ornekler\giris_bildir.py
```

Başka bir bilgisayardaki yerel sistem Wi-Fi/Ethernet adresini kullanır. Buluttaki bilet platformu bilgisayarının özel IP adresine doğrudan ulaşamaz. Veriyi o platformdan çeken yerel bir istemci veya CSV aktarımı kullanılabilir. API anahtarını döndürmek eski anahtarı geçersiz kılar. Kaynağı kapatmak o kaynağın harici bilet ve girişlerini duraklatır. Kişiye ait tüm biletler için **Katılımcılar → Düzenle → Biletleri iptal et** seç.

## Kod yazmadan CSV aktar

**Katılımcılar → CSV içe aktar** yolunda kaynak ve dosyayı seç. Kimlik ve ad sütunlarını eşleştir. Bilet ve etiket sütunları isteğe bağlıdır. UTF-8 metin, virgül, noktalı virgül veya sekme kullanabilirsin. İstek başına sınır 2.000 kayıt ve 2 MB metindir. Çakışma veya geçersiz satır olursa paket bütünüyle geri alınır. [Örnek dosya](ornekler/katilimcilar.csv)

Kişisel QR’ı panelde **Bilet** düğmesiyle yazdırabilir veya bağlantısını sahibine verebilirsin. Harici QR başka bir platformu açıyorsa önce ortak salon QR’ını okut, ardından TekHak sayfasında kişisel QR’ı **Kamerayla çek** veya **QR görseli seç** ile doğrula. Metin kodu da aynı bilet eşleştirmesini kullanır.

Her ödülün adı ve kontenjanı organizatörün çekiliş ayarlarında belirlenir. Kayıt kaynağı değişse de onaylı katılımcı havuzu, tek hak ve ödül başına yedek sırası aynı şekilde işler.
