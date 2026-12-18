"""Teslim edilecek kaynak programların beklenen sonuçları ve uçtan uca denetimi."""
import unittest
from dataclasses import dataclass

from parklang.interpreter import calistir
from parklang.parser import GRAMMAR, LR1, SyntaxHatasi
from parklang.scanner import LexicalError, tara
from parklang.semantic import SemanticError, denetle

ORNEKLER = GRAMMAR.parents[1] / "ornekler"


@dataclass(frozen=True)
class Beklenti:
    konu: str
    kapasite: int
    # Her olay için (araç, yer, süre, kuruş). Yer yoksa ret, süre varsa çıkış.
    olaylar: tuple
    gelir: int
    park: tuple = ()


@dataclass(frozen=True)
class Hata:
    konu: str
    tur: str
    satir: int
    sutun: int
    ipucu: str


BEKLENEN = {
    1: Beklenti("Duyurudaki iki saatlik park", 12, (
        ("car1", 1, None, None), ("car1", 1, 120, 10000)), 10000),
    5: Beklenti("Dolu otopark, ret ve boşalan yerin yeniden kullanımı", 2, (
        ("car1", 1, None, None), ("car2", 2, None, None), ("car3", None, None, None),
        ("car1", 1, 120, 10000), ("car3", 1, None, None),
        ("car2", 2, 120, 10000), ("car3", 1, 60, 5000)), 25000),
    7: Beklenti("90 dakika ve içeride kalan araçlar", 3, (
        ("car1", 1, None, None), ("car2", 2, None, None),
        ("car1", 1, 90, 7500), ("car3", 1, None, None)), 7500, ((1, "car3"), (2, "car2"))),
    8: Beklenti("12 olaylık sunum senaryosu", 12, (
        *((f"car{i}", i, None, None) for i in range(1, 9)),
        ("car2", 2, 90, 7500), ("car5", 5, 60, 5000),
        ("car9", 2, None, None), ("car1", 1, 135, 11250)), 23750,
        ((2, "car9"), (3, "car3"), (4, "car4"), (6, "car6"), (7, "car7"), (8, "car8"))),
    9: Beklenti("Olay içermeyen boş otopark", 2, (), 0),
    10: Beklenti("Boş yer varken iç içe IF ile ret", 3, (
        ("A1", 1, None, None), ("B2", None, None, None),
        ("A1", 1, 30, 3000), ("B2", 1, None, None)), 3000, ((1, "B2"),)),
    11: Beklenti("Gün sınırları, sıfır dakika ve tekrar giriş", 2, (
        ("arac_1", 1, None, None), ("arac_1", 1, 0, 0),
        ("arac_1", 1, None, None), ("arac_1", 1, 59, 5900)), 5900),
    12: Beklenti("Büyük ve küçük harf ayrımı, kuruşa yuvarlama", 2, (
        ("a", 1, None, None), ("A", 2, None, None),
        ("a", 1, 1, 2), ("A", 2, 2, 3)), 5),
    2: Hata("Eksik dakika basamağı", "Lexical Error", 5, 16, "HH:MM"),
    3: Hata("Önceki satırda noktalı virgül eksik", "Syntax Error", 6, 1, "';'"),
    4: Hata("Park hâlindeki araç yeniden geliyor", "Semantic Error", 10, 8, "zaten otoparkta"),
    6: Hata("Dolu otoparka zorla yer atama", "Semantic Error", 10, 8, "Otopark dolu"),
    13: Hata("Araç adında geçersiz karakter", "Lexical Error", 5, 11, "'@'"),
    14: Hata("Araç kimliği yerine sayı", "Syntax Error", 5, 8, "araç kimliği"),
    15: Hata("Saat doğru biçimde fakat aralık dışında", "Semantic Error", 5, 16, "Geçersiz saat"),
    16: Hata("Girişten daha erken çıkış", "Semantic Error", 6, 16, "geriye gidemez"),
    17: Hata("İçeride olmayan araç için çıkış", "Semantic Error", 5, 8, "çıkış yapamaz"),
    18: Hata("Kapasite sıfır", "Semantic Error", 1, 18, "Kapasite"),
    19: Hata("Saatlik ücret sıfır", "Semantic Error", 2, 7, "Saatlik ücret"),
    20: Hata("IF bloğundan sonra ELSE eksik", "Syntax Error", 3, 43, "ELSE"),
}


def dosya(no):
    yol, = ORNEKLER.glob(f"{no:02}-*.park")
    return yol


def incele(parser, no):
    """Gerçek tarama, ayrıştırma ve anlam denetiminden sonra yalnızca geçerli dosyayı çalıştır."""
    metin = dosya(no).read_text(encoding="utf-8-sig")
    kok = None
    try:
        kok = parser.cozumle(tara(metin)).kok
        program = denetle(kok)
    except (LexicalError, SyntaxHatasi, SemanticError) as hata:
        return kok, str(hata)
    return kok, calistir(program)


class SenaryoTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = LR1(GRAMMAR.read_text(encoding="utf-8-sig"))

    def dogrula(self, no):
        b = BEKLENEN[no]
        kok, sonuc = incele(self.parser, no)
        if isinstance(b, Hata):
            self.assertIsInstance(sonuc, str)
            self.assertTrue(sonuc.startswith(f"{b.tur} · Satır {b.satir}, sütun {b.sutun} ·"), sonuc)
            self.assertIn(b.ipucu, sonuc)
            self.assertEqual(kok is not None, b.tur == "Semantic Error")
            return
        self.assertNotIsInstance(sonuc, str)
        self.assertEqual(sonuc.kapasite, b.kapasite)
        self.assertEqual(sonuc.gelir, b.gelir)
        self.assertEqual(sonuc.park, b.park)
        self.assertEqual(sonuc.bos, b.kapasite - len(b.park))
        self.assertEqual(len(sonuc.kayitlar), len(b.olaylar))
        dolu = gelir = 0
        for k, olay in zip(sonuc.kayitlar, b.olaylar):
            self.assertEqual((k.arac, k.yer, k.sure, k.ucret), olay)
            _, yer, sure, ucret = olay
            tur = "Ret" if yer is None else "Giriş" if sure is None else "Çıkış"
            self.assertEqual(k.islem, tur)
            dolu += {"Giriş": 1, "Ret": 0, "Çıkış": -1}[tur]
            gelir += ucret or 0
            self.assertEqual((k.dolu, k.gelir), (dolu, gelir))


for numara in sorted(BEKLENEN):
    setattr(SenaryoTesti, f"test_program_{numara:02}", lambda self, no=numara: self.dogrula(no))
