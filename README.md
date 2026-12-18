# ParkLang

Compiler Design · P5 · Akıllı otopark simülasyonu

## Aşama 14 · Sunum ve prova

[Çevrimdışı sunumu açın](output/sunum/ParkLang-Sunum.html). Ok tuşlarıyla ilerleyin.
**N** ile konuşmacı notlarını gösterin. **F** tam ekrana geçer ve notları gizler.
**Esc** ile çıkın. **Canlı demo** düğmesi son slayttaki prova adımlarını açar.
Uygulamayı **ParkLang.cmd** ile ayrıca başlatın.

## Aşama 13 · Teknik rapor

[Raporu PDF olarak açın](output/rapor/ParkLang-Teknik-Rapor.pdf) veya
[Word dosyasını düzenleyin](output/rapor/ParkLang-Teknik-Rapor.docx).

## Aşama 12 · Kaynak program testleri

[Test sonuçlarını açın](output/testler/Test-Sonuclari.html). İlk tabloda senaryo adına
tıklayarak kaynak kodunu ve beklenen sonuçla gerçek sonucu karşılaştırabilirsiniz.
8 geçerli örneğin olay kayıtları ve Parse Tree görüntüleri, 12 geçersiz örneğin ise
hata mesajları yer alır. Bağlantıların çalışması için klasör düzenini koruyun.

### Uygulamayı çalıştırma

Windows’ta **ParkLang.cmd** dosyasına çift tıklayın. İlk örnek otomatik taranır.
**Dosya aç** ile `ornekler/08-sunum.park` dosyasını seçin. **Çalıştır** düğmesiyle onaylanan
programı yürütün. **Simülasyon** sekmesinde araçların hareketini izleyin.
**Çıktı** sekmesinde programın tamamına ait toplam gelir,
boş ve dolu yer sayıları ile olay günlüğü görünür. Her çalıştırma boş otoparkla başlar.

### Bir olayı kodda ve otoparkta izleme

1. `05-dolu-otopark.park` dosyasını açıp **Çalıştır** düğmesine basın.
2. **Çıktı** sekmesine geçin. Oynatma duraklar. Tabloda o sıradaki olay seçilir.
3. Saat 10.00’daki ret satırına tıklayın. Solda ilgili komut seçilir. **Simülasyon** sekmesine dönün. İki park yeri dolu ve o ana kadarki gelir 0 TL olmalıdır.
4. **Çıktı** üzerinden 11.00’deki car3 girişini seçin. **Simülasyon** artık 01 numaralı yerde car3 aracını ve 100 TL gelir gösterir. **Oynat** ile buradan devam edebilirsiniz.

**Çıktı** her zaman programın tamamını özetler. **Simülasyon** seçilen olayın sonundaki durumu gösterir. Bu örnekte son gelir 250 TL’dir.

### Oynatma

- Yeşil yerler boş, mercan renkli yerler doludur. Araç kimliği ve yer numarası her dolu yerde görünür.
- **Duraklat** hareketi dondurur. **Oynat** kaldığı yerden devam eder. **Başa dön** park yerlerini ve geliri sıfırlar.
- **İleri**, **Geri** ve olay çubuğu ile bir olayın sonuna gidin. Oynatma hızı 0,5× ile 4× arasında değişebilir.
- Saat ve kaynak vurgusu işlenen olayı gösterir. Doluluk ve gelir, hareket tamamlanınca güncellenir.
- 12’den fazla yer varsa sayfa oklarıyla gezebilirsiniz. Oynatırken ilgili sayfa otomatik seçilir.
- Diğer sekmelere geçmek oynatmayı duraklatır. Devam etmek için Simülasyon sekmesinde Oynat’a basın.
- Dosya seçicisi açılınca simülasyon duraklar. İptal ederseniz açık program ve o ana kadarki konum korunur.

Kaynak metni değiştirdikten sonra önce **Analiz et**, ardından **Çalıştır** düğmesine basın.
Lexical Error, Syntax Error veya Semantic Error varsa çalıştırma kapalı kalır.

**Dosya aç** ile `ornekler` klasöründen aşağıdaki dosyaları deneyin.

| Dosya | Beklenen sonuç |
| --- | --- |
| 01-otopark.park | car1 iki saat için 100 TL öder. 12 yer boş kalır. |
| 04-tekrar-giris.park | İkinci car1 seçilir. Hata mesajında ilk giriş saati ve satırı görünür. |
| 05-dolu-otopark.park | 7 olay, 1 ret ve 250 TL gelir. car3 ikinci gelişinde 01 numaralı yere girer. |
| 06-kapasite-asimi.park | Yer kalmadığında ASSIGN SLOT seçildiği için car3 üzerinde hata oluşur. |
| 07-dakika-hesabi.park | 90 dakika için 75 TL gelir. car3 ve car2 içeride kalır. |
| 08-sunum.park | 12 olay sonunda 6 dolu, 6 boş yer ve 237,50 TL gelir. car9 boşalan 02 numaralı yere girer. |

Interpreter, onaylanan Parse Tree içindeki olayları dosya sırasıyla gezer.
Her girişte WHEN ENTER bloğunda seçilen dalı uygular. ASSIGN SLOT en küçük numaralı
boş yeri kullanır. REJECT kaydı doluluğu ve geliri değiştirmez. Çıkışta WHEN EXIT
bloğundaki CALCULATE FEE ve RELEASE SLOT komutları sırayla çalışır. Her çıkışın
ücreti dakika üzerinden hesaplanır, en yakın kuruşa yuvarlanır ve gelire eklenir.

Parser’ın Accept kararı yalnızca söz diziminin geçerli olduğunu gösterir. Semantic Analysis
geçici bir araç listesiyle giriş koşullarını, saatleri ve olay sırasını denetler.
İlk hatada kontrol durur. Parse Tree incelenebilir ancak programa çalıştırma onayı verilmez.
Kaynak metinde yapılan her değişiklik eski onayı ve çıktıyı kaldırır.

### Parse Tree

**Parse Tree** sekmesinde yeşil bir dala tıklayın. İlgili kaynak metin solda seçilir,
uygulanan Grammar kuralı altta görünür. Mavi yapraklar token’ları, turuncu ε ise
boş üretimi gösterir. **Tümünü aç** ile bütün ağacı, **Özet** ile ana dalları
görebilirsiniz. Fare tekerleği ile yakınlaşın, boş alandan sürükleyerek gezinin.
Kaynak değiştiğinde ağaç temizlenir. **Analiz et** ile güncel ağacı üretin.

### Diğer kontroller

1. Sağdaki token tablosunda bir satıra tıklayın. Solda ilgili metin seçilir.
2. **Dosya aç** ile `ornekler/02-hatali-saat.park` dosyasını açın.
3. Satır 5’teki `09:7` ifadesini `09:07` yapıp **Analiz et** düğmesine basın.
4. `ornekler/03-eksik-noktali-virgul.park` dosyasını açın. Parser, 6. satırda DEPART ile karşılaştığında eksik noktalı virgülü bildirir. 5. satırın sonuna `;` ekleyip tekrar analiz edin.
5. **LR(1) adımları** sekmesinde bir Reduce satırına tıklayın. Altta ilgili kural görünür. Soldaki seçim o andaki Lookahead konumudur.
6. **Grammar**, **Item Sets** ve **ACTION / GOTO** sekmelerinden kuralları ve üretilen tabloları inceleyin.

Düzenlemeler bellekte kalır. Başka bir dosya açıldığında kaybolur.
Örneğin `09:7` biçim hatası nedeniyle Scanner’da durur. `25:85` ise TIME token’ı olarak
tanınır ve geçerli saat aralığının dışında olduğu için Semantic Analysis sırasında reddedilir.

## Parser çıktıları

Uygulama her açılışta BNF dosyasından tabloları yeniden hesaplar.
Rapor ekini güncellemek için proje klasöründe `.\.venv\Scripts\python.exe -m parklang.parser` komutunu çalıştırın.
Bu komut [LR(1) tablolarını](grammar/LR1-Tablolar.txt) yeniden yazar.

## Yeni bir bilgisayarda kurulum

Windows üzerinde 64 bit Python 3.11 ile test edildi. İlk kurulumda paketleri
indirmek için internet gerekir. Proje klasöründe PowerShell açın ve çalıştırın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m parklang
```

Sonraki açılışlarda yalnızca son komut veya **ParkLang.cmd** yeterlidir.
Başka bir bilgisayara taşırken yerel `.venv` klasörünü kopyalamayın.
Hedef bilgisayarda ortamı yeniden oluşturun.

## Kontroller

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe grammar/dogrula.py
```

Yalnızca 20 kaynak program testini çalıştırmak için
`.\.venv\Scripts\python.exe -m unittest tests.test_senaryolar -v` komutunu kullanın.
HTML ve PNG dosyalarını yenilemek için `.\.venv\Scripts\python.exe -m tests.kanitlar`
komutunu ayrı bir PowerShell penceresinde proje kökünden çalıştırın. Bu komut testler
başarılı olduğunda mevcut test ekini yeniden yazar.

## Dosyalar

- [Grammar](grammar/ParkLang.bnf) ve [dil tanımı](grammar/Dil-Tanimi.md)
- [Grammar doğrulama sonuçları](grammar/Grammar-Dogrulama.md)
- [Uygulama giriş noktası](parklang/__main__.py) ve [başlangıç ekranı](parklang/ui.py)
- [Kurulum testleri](tests/test_kurulum.py)
- [Scanner](parklang/scanner.py), [DFA geçişleri](grammar/Scanner.md) ve [testler](tests/test_scanner.py)
- [Parser](parklang/parser.py) ve [çakışma testleri](tests/test_parser.py)
- [Parse Tree görünümü](parklang/agac.py) ve [ağaç testleri](tests/test_agac.py)
- [Semantic Analysis](parklang/semantic.py) ve [olay testleri](tests/test_semantic.py)
- [Interpreter](parklang/interpreter.py), [çıktı paneli](parklang/cikti.py) ve [çalıştırma testleri](tests/test_interpreter.py)
- [Simülasyon](parklang/simulasyon.py), [otopark çizimi](parklang/otopark.py), [düzenleyici](parklang/editor.py) ve [oynatma testleri](tests/test_simulasyon.py)
- [Uçtan uca entegrasyon testleri](tests/test_entegrasyon.py)
- [Sabitlenmiş paket sürümleri](requirements.txt)
- [Proje takip rehberi](output/pdf/ParkLang-Proje-Takip-Rehberi.pdf)
