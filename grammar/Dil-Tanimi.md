# ParkLang dil tanımı

P5 · Aşama 02 · İncelemeye hazır

Resmî CFG kuralları [ParkLang.bnf](ParkLang.bnf) dosyasındadır. Parser ve rapor için bu dosya esas alınacak. Başlangıç simgesi `<Program>` olur. Production numaraları dosyadaki sıraya göre 1’den başlar. LR(1) tablosu oluşturulurken eklenecek başlangıç kuralı için 0 ayrılmıştır.

## Programın yapısı

| Production | Karar |
| --- | --- |
| 1-3 | Kapasite, saatlik fiyat, giriş bloğu ve çıkış bloğu bu sırayla birer kez yazılır. Olaylar en sonda yer alır. |
| 4-8 | Giriş bloğunda tek karar bulunur. Her dal yer atar, talebi reddeder veya başka bir koşula geçer. Her `IF` kendi `ELSE` dalını içerir. Her iki dal da süslü parantezle çevrilir. |
| 9-18 | Sol tarafta boş, dolu veya toplam yer sayısı bulunur. Sağ tarafta negatif olmayan bir tam sayı yer alır. Tek karşılaştırma yapılır. |
| 19-21 | Çıkış bloğunda önce ücret hesaplanır, sonra park yeri boşaltılır. |
| 22-27 | Olay listesi boş olabilir. Her yeni olay listenin sonuna eklenir. Giriş ve çıkış olaylarının dosyadaki sırası korunur. |

## Scanner ve Parser arasındaki token adları

Anahtar kelimelerin token adları yazılışlarıyla aynıdır. Aşağıdaki gruplar, kelimelerin dilde hangi amaçla kullanıldığını gösterir.

| Grup | Anahtar kelimeler |
| --- | --- |
| Tanımlar | `PARKING` `CAPACITY` `PRICE` `PER` `HOUR` |
| Bloklar | `WHEN` `ENTER` `EXIT` |
| Koşullar | `IF` `ELSE` `FREE` `OCCUPIED` ve tanımlarda da kullanılan `CAPACITY` |
| İşlemler | `ASSIGN` `SLOT` `REJECT` `CALCULATE` `FEE` `RELEASE` |
| Olaylar | `ARRIVE` `DEPART` `AT` |

| Token | Kaynak metin veya düzenli ifade |
| --- | --- |
| `IDENTIFIER` | `[A-Za-z][A-Za-z0-9_]*` |
| `NUMBER` | `[0-9]+` |
| `TIME` | `[0-9]{2}:[0-9]{2}` |
| `LBRACE`, `RBRACE`, `SEMICOLON` | Sırasıyla `{`, `}`, `;` |
| `LT`, `LE`, `EQ`, `NE`, `GE`, `GT` | Sırasıyla `<`, `<=`, `==`, `!=`, `>=`, `>` |

- Tarama soldan sağa yapılır. Her konumda en uzun geçerli eşleşme seçilir. Örneğin `>=` tek token olur. `09:00` tek bir `TIME` olarak okunur.
- Kelimenin tamamı okunur. Büyük harfle yazılmış bir anahtar kelimeyle tam eşleşirse o kelimenin token türü kullanılır. Diğer geçerli adlar `IDENTIFIER` olur. `FREE` ayrılmıştır, `FREE1` ve `free` araç adı olabilir. `car1` ile `Car1` farklıdır.
- Boşluk, sekme ve satır sonları token üretmez. Satır ve sütun bilgileri korunur. Basit komutların sonunda noktalı virgül zorunludur. Blok kapanışından sonra noktalı virgül yazılmaz.
- `09:7` gibi eksik saatler Lexical Error üretir. Saat ve dakika iki basamaklı olmalıdır. `25:85` biçim kontrolünden geçer, değer kontrolünde reddedilir.
- Dosya sonunda Parser için `EOF` işareti kullanılır. Kaynak dosyada kullanıcı bu işareti yazmaz. BNF içindeki `ε` boş dizidir ve token üretmez. BNF dosyasındaki `#` satırları yalnızca Grammar açıklamalarıdır.

## Semantic Analysis için ayrılan kurallar

| Durum | Beklenen davranış |
| --- | --- |
| Kapasite ve fiyat | Her ikisi de sıfırdan büyük olmalı. Koşul eşiği sıfır olabilir. |
| Zaman | Tek gün içinde 00:00-23:59 aralığı geçerli. Zaman geriye gidemez. Eşit saatlerde dosya sırası geçerli. |
| Giriş | Park hâlindeki aracın ikinci giriş talebi hatadır. Diğer taleplerde giriş kuralı değerlendirilir. En küçük numaralı boş yer atanır. |
| Dolu otopark | `REJECT` geçerli bir sonuçtur. Yer kalmadığında `ASSIGN SLOT` seçilirse kapasite hatası oluşur. |
| Çıkış | Yalnızca park hâlindeki araç çıkabilir. Çıkan veya daha önce reddedilen araç yeniden giriş isteyebilir. |
| Ücret | Saatlik fiyat × park süresi (dakika) / 60. Her çıkışta en yakın kuruşa yuvarlanır. Yarım kuruş yukarı yuvarlanır. Gelir yalnızca çıkışta artar. |

Dosyada hata varsa simülasyon başlatılmaz. Giriş talebinin kurala uygun biçimde reddedilmesi sonraki olayları engellemez.

## Tasarımın sınırı

Bu aşamada dilin kuralları tanımlandı. Örneklerden türetim, erişilebilirlik ve üretkenlik kontrolleri 3. aşamaya, LR(1) tablosundaki çakışmaların kesin kontrolü 6. aşamaya aittir.
