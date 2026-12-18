# ParkLang Grammar doğrulama sonuçları

P5 · Aşama 03 · 15 Aralık 2026

**44 farklı token dizisinin tamamında beklenen sonuç alındı.** Mevcut [Grammar](ParkLang.bnf) için değişiklik gerekmedi.

| Kontrol | Sonuç |
| --- | --- |
| Başlangıç simgesinden erişilebilen non-terminal | 16/16 |
| Sonlu bir terminal dizisi üretebilen non-terminal | 16/16 |
| Dil tanımıyla uyumlu terminal türü | 33/33 |
| Yinelenen production | 0 |
| Boş dizi üretebilen tek yapı | `<EventList>` |
| Testlerde kullanılan production | 27/27 |
| Türetilebilen geçerli diziler | 24/24 |
| Reddedilen hatalı diziler | 20/20 |

## Örneklerin kapsamı

Altı giriş örneği duyurudaki P5 programını, takip rehberindeki yedi olayı, olaysız otoparkı, doğrudan reddi, iki dalda iç içe koşulları ve tek girişi kapsar. Diğer 18 örnekte üç ölçünün her biri altı karşılaştırma operatörüyle sınandı.

| Reddedilen grup | Adet | Örnekler |
| --- | ---: | --- |
| Dosya ve tanımlar | 5 | Boş dosya, eksik veya yinelenen kapasite, eksik fiyat, ters tanım sırası |
| Bloklar ve kararlar | 9 | Eksik giriş veya çıkış bloğu, boş karar, çift karar, eksik ELSE, eksik kapanış, eksik operatör, hatalı eşik türü, ters çıkış işlemleri |
| Olaylar ve dosya sonu | 6 | Bloklardan önce olay, eksik kimlik, eksik AT, TIME yerine NUMBER, eksik noktalı virgül, sonda fazla simge |

## P5 örneğinin türetimi

Her adımda en soldaki non-terminal genişletildi. Aşağıdaki numaralar BNF dosyasındaki production sırasına karşılık gelir.

```text
1 2 3 4 5 8 9 10 18 5 6 5 7 19 20 21 23 23 22 24 26 25 27
```

22 numaralı kural olay listesinin boş başlangıcını, 24 ve 26 araç girişini, 25 ve 27 araç çıkışını üretir. Denetim aracı, her olumlu örnekte türetimi yeniden uygulayıp elde edilen diziyi beklenen token dizisiyle birebir karşılaştırdı.

## Tekrar çalıştırma ve sınırlar

Proje kökünde Python 3.9 veya üzeriyle `python grammar/dogrula.py` çalıştırılır. [Denetim aracı](dogrula.py) yalnızca Python standart kütüphanesini kullanır. Sonuç beklenenden farklıysa hata ile durur.

Denetim doğrudan token türleriyle yapıldı. Scanner, olayların mantıksal geçerliliği ve ücret hesabı bu çalışmanın dışında. Bu sonuçlar tek başına Grammar için belirsizlik olmadığını kanıtlamaz. LR(1) çakışmaları 6. aşamada ACTION/GOTO tabloları oluşturulurken denetlenecek. Uçtan uca test programları 12. aşamada ayrıca çalıştırılacak.
