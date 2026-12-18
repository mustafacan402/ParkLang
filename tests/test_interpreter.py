import unittest

from parklang.interpreter import calistir
from parklang.parser import GRAMMAR, LR1
from parklang.scanner import tara
from parklang.semantic import denetle


class InterpreterTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = LR1(GRAMMAR.read_text(encoding="utf-8-sig"))
        cls.ornekler = GRAMMAR.parents[1] / "ornekler"

    def program(self, metin):
        return denetle(self.parser.cozumle(tara(metin)).kok)

    def ornek(self, ad):
        return self.program((self.ornekler / ad).read_text(encoding="utf-8-sig"))

    def kisa(self, olaylar, karar="ASSIGN SLOT;", fiyat=50):
        return calistir(self.program(f"""PARKING CAPACITY 3;
        PRICE {fiyat} PER HOUR;
        WHEN ENTER {{ {karar} }}
        WHEN EXIT {{ CALCULATE FEE; RELEASE SLOT; }}
        {olaylar}"""))

    def test_duyuru_ve_tekrar(self):
        p = self.ornek("01-otopark.park")
        sonuc = calistir(p)
        self.assertEqual((sonuc.gelir, sonuc.bos, sonuc.park), (10000, 12, ()))
        self.assertEqual(sonuc, calistir(p))
        self.assertEqual(sonuc.kayitlar[-1].sure, 120)

    def test_dolu_ve_ret(self):
        s = calistir(self.ornek("05-dolu-otopark.park"))
        self.assertEqual([k.yer for k in s.kayitlar], [1, 2, None, 1, 1, 2, 1])
        self.assertEqual([k.dolu for k in s.kayitlar], [1, 2, 2, 1, 2, 1, 0])
        self.assertEqual([k.gelir for k in s.kayitlar], [0, 0, 0, 10000, 10000, 20000, 25000])
        self.assertEqual(s.kayitlar[2].islem, "Ret")
        self.assertEqual(s.kayitlar[-1].sure, 60)

    def test_dakika_ve_aktif_park(self):
        s = calistir(self.ornek("07-dakika-hesabi.park"))
        self.assertEqual((s.gelir, s.bos), (7500, 1))
        self.assertEqual(s.park, ((1, "car3"), (2, "car2")))

    def test_kurus_ve_ayni_dakika(self):
        s = self.kisa("""ARRIVE a AT 09:00; DEPART a AT 09:01;
                         ARRIVE a AT 09:01; DEPART a AT 09:03;
                         ARRIVE a AT 09:03; DEPART a AT 09:03;""", fiyat=1)
        self.assertEqual([k.ucret for k in s.kayitlar], [None, 2, None, 3, None, 0])
        self.assertEqual(s.gelir, 5)

    def test_en_kucuk_yer(self):
        s = self.kisa("""ARRIVE a AT 10:00; ARRIVE b AT 10:00; ARRIVE c AT 10:00;
                         DEPART c AT 10:01; DEPART a AT 10:01; ARRIVE d AT 10:02;""")
        self.assertEqual(s.park, ((1, "d"), (2, "b")))

    def test_ic_ice_karar(self):
        olay = "ARRIVE a AT 09:00; ARRIVE b AT 09:00;"
        kosul = """IF CAPACITY == 3 {
            IF OCCUPIED < 1 { ASSIGN SLOT; } ELSE { REJECT; }
        } ELSE { REJECT; }"""
        self.assertEqual(self.kisa(olay, kosul).bos, 2)
        self.assertEqual(self.kisa(olay, kosul.replace("< 1", "< 2")).bos, 1)

    def test_bos_olaylar(self):
        s = self.kisa("")
        self.assertEqual((s.bos, s.gelir, s.kayitlar), (3, 0, ()))

    def test_onaysiz(self):
        with self.assertRaises(TypeError):
            calistir(None)
