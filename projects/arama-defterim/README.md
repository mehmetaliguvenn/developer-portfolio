**Türkçe** · [English](README.en.md) · [Portföy](../../README.md)

# Arama Defterim | Kayıt güvenilirliği

Bir görüşme notunu kaydedip uygulamayı kapattıktan sonra başka bir tarayıcıda açabilmek istedim. Her oturum aynı klasördeki JSON dosyasını okuyor. Python servisi yeni kaydı önce geçici dosyaya yazıyor. Yazma tamamlanınca önceki dosyayı atomik olarak değiştiriyor. Her düzenlemede kullanıcının ilk açtığı sürüm de kontrol ediliyor.

**29 Kasım 2026** tarihinde klasöre otomatik kayıt sürümündeki Python `unittest` testleri Linux üzerinde geçici klasörlerle ve sentetik kayıtlarla çalıştırıldı. **7 test geçti, 0 test başarısız oldu.**

| Denenen durum | Gözlenen sonuç |
| --- | --- |
| Kaydetme ve yeniden açma | Türkçe karakterler, ek alanlar ve önceki kayıt yedeği korundu. |
| Disk dolu hatası | Hata çağırana iletildi, asıl dosya aynı kaldı. |
| Bozuk JSON | Okuma hatası bildirildi ve hasarlı dosya inceleme için korundu. |
| İki sekmede düzenleme | İlk kayıt yazıldı, eski sürümden gelen ikinci yazma isteği reddedildi. |
| İlk açılış ve güncelleme | İlk dosya oluşturuldu. Güncelleme sırasında mevcut kayıtlar korundu. |
| İkinci yazıcı süreç | Klasör kilidi ikinci yazıcıyı engelledi. İlk süreç kapanınca kilit serbest bırakıldı. |
| Yerel servise erişim | Geçerli oturum okuyabildi. Yetkisiz ve başka kaynaktan gelen istekler reddedildi. |
