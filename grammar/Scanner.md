# Scanner · Aşama 05

[Scanner](../parklang/scanner.py), kaynak metni soldan sağa okur. Her token için tür, lexeme, satır ve sütun kaydedilir. Başlangıç konumu (1, 1) olur. CRLF ve CR tek satır sonuna dönüştürülür. Sekme tek karakter sayılır. Son konuma boş lexeme ile EOF eklenir.

## Sayı ve saat için DFA

R, 0 ile 9 arasındaki bir rakamdır. Tablodaki çizgi, rakam veya iki nokta okunduğunda geçişin bulunmadığını gösterir. Bu durumda Scanner hatalı saat bildirir. Diğer karakterler veya dosya sonu geldiğinde mevcut durumun kabul türü kullanılır. Kabul türü yoksa saat eksiktir.

| Durum | R | `:` | Kabul |
| --- | --- | --- | --- |
| başla | tek | - | - |
| tek | çift | - | NUMBER |
| çift | uzun | ayraç | NUMBER |
| uzun | uzun | - | NUMBER |
| ayraç | dakika | - | - |
| dakika | saat | - | - |
| saat | - | - | TIME |

## Diğer token türleri

- Adlar `[A-Za-z][A-Za-z0-9_]*` ile eşleşir. Tam eşleşme anahtar kelimeler kümesindeyse o tür seçilir. Örneğin `FREE` anahtar kelime, `FREE1` ise IDENTIFIER olur.
- Önce iki karakterli operatörlere bakılır. Bu sayede `>=` tek GE üretir. Tek başına `!` veya `=` eksik operatör hatası verir.
- Tanınmayan karakterler taramayı durdurur. Hata mesajında ilk sorunlu konum gösterilir. Hatalı saatlerde konum saatin başlangıcıdır.
- Grammar ile paylaşılan adlar [dil tanımındadır](Dil-Tanimi.md).
