# TekHak

**Geliştirici / Developer: Mehmet Ali Güven**  
Magüven Studio · [maguven.shop/tr](https://maguven.shop/tr/)

[Türkçe](#türkçe) · [English](#english)

## Türkçe

TekHak; doğrulanmış etkinlik kaydı, bilet/QR ile katılım onayı ve sıralı
asil–yedek çekilişi için tasarlanan bir web uygulaması projesidir.

**Mevcut durum:** Ürün fikri, arayüz taslakları ve geliştirme planı.
Bu pakette çalıştırılabilir uygulama kodu bulunmuyor.

- İlk giriş kaydı otomatik olarak onay bekleyen katılımcıya dönüşür.
- Kişi biletini veya kişisel kodunu doğrulayarak evet/hayır yanıtı verir.
- Aynı katılımcıya aynı etkinlikte ikinci çekiliş hakkı verilmez.
- Çekilişe aktif kayıtlar girer; asil ve sıralı yedekler belirlenir.
- Ödül onayı gelmezse sıradaki uygun yedek çağrılır.

İlk teknik plan: **Cloudflare Workers + D1**. Katılımcıya yeni bir platform
üyeliği zorunlu tutulmaması ve ekiplerin kendi altyapısında çalıştırabilmesi
hedefleniyor. Gerçek bilet kaynağı ve entegrasyon geliştirmede netleştirilecek.

Lisans henüz seçilmedi. MIT ve önceden izin gerektiren modelin farkları
[lisans notlarında](notlar/05_Lisans_ve_Public_Repo_Notlari.txt) açıklanıyor.
Etkin bir MIT LICENSE dosyası bu pakete eklenmedi.

Başlamak için [00_BURADAN_BASLA.txt](00_BURADAN_BASLA.txt) dosyasını açın.

### Arayüz taslakları

**Salon QR ekranı**

![Salon QR ekranı](gorseller/01_Salon_QR_Katilim_Ekrani.png)

**Telefonda katılım onayı ve bilet doğrulama**

![Mobil katılım](gorseller/02_Mobil_Katilim_Onayi_ve_Bilet_Dogrulama.png)

**Katılımcı yönetimi**

![Katılımcı paneli](gorseller/03_Katilimci_Yonetim_Paneli.png)

**Çekiliş: 10 asil ve 10 yedek**

![Asil ve yedekler](gorseller/04_Cekilis_10_Asil_10_Yedek.png)

**Ödül onayı ve yedekten çağrı**

![Ödül onayı](gorseller/05_Odul_Onayi_ve_Yedekten_Cagri.png)

GDG Hatay için bağımsız tasarım önerisidir. QR kodlar ve veriler temsilidir.

## English

TekHak is a web application concept for verified event participation,
ticket/QR confirmation, and ordered primary and reserve raffle winners.

**Current stage:** Product design and implementation planning. This package
contains five UI concept images and planning notes, not executable software.

The proposed workflow imports or receives verified attendee records,
confirms participation against a personal ticket, preserves one entry per
event and attendee, and promotes the next eligible reserve if a primary
winner declines or does not confirm their prize.

The initial technical target is **Cloudflare Workers + D1**. Self-hosting
and no additional participant account are design goals. Ticket integration
and licensing remain to be finalized. No operative MIT license is included.

The GDG Hatay screens are an independent design proposal with fictional
data and illustrative QR codes.

**Developer: Mehmet Ali Güven.**
