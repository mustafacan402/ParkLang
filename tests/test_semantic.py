import unittest

from parklang.parser import GRAMMAR, LR1
from parklang.scanner import tara
from parklang.semantic import SemanticError, denetle


class AnlamTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = LR1(GRAMMAR.read_text(encoding="utf-8-sig"))

    def kontrol(self, olay="", karar="ASSIGN SLOT;", kapasite=2, fiyat=50):
        metin = f"""PARKING CAPACITY {kapasite};
PRICE {fiyat} PER HOUR;
WHEN ENTER {{ {karar} }}
WHEN EXIT {{ CALCULATE FEE; RELEASE SLOT; }}
{olay}"""
        return denetle(self.parser.cozumle(tara(metin)).kok)

    def test_bos_program(self):
        sonuc = self.kontrol()
        self.assertEqual((sonuc.kapasite, sonuc.saatlik_fiyat, sonuc.olay_sayisi), (2, 50, 0))

    def test_sifir(self):
        for alan, satir in [("kapasite", 1), ("fiyat", 2)]:
            with self.subTest(alan=alan), self.assertRaises(SemanticError) as hata:
                self.kontrol(**{alan: 0})
            self.assertEqual(hata.exception.token.satir, satir)

    def test_saat_araligi(self):
        self.kontrol("ARRIVE a AT 00:00; DEPART a AT 23:59;")
        for saat in ["24:00", "00:60", "25:85"]:
            with self.subTest(saat=saat), self.assertRaises(SemanticError) as hata:
                self.kontrol(f"ARRIVE car1 AT {saat};")
            self.assertEqual(hata.exception.token.sutun, 16)

    def test_zaman_sirasi(self):
        for karar in ("REJECT;", "ASSIGN SLOT;"):
            with self.assertRaisesRegex(SemanticError, "geriye"):
                self.kontrol("ARRIVE a AT 10:01; ARRIVE b AT 10:00;", karar)

    def test_ayni_dakika_ve_yeniden_giris(self):
        sonuc = self.kontrol("ARRIVE a AT 10:00; DEPART a AT 10:00; ARRIVE a AT 10:00;",
                             kapasite=1)
        self.assertEqual(sonuc.olay_sayisi, 3)

    def test_tekrar_giris_doluyken_de_hatali(self):
        with self.assertRaisesRegex(SemanticError, "zaten otoparkta") as hata:
            self.kontrol("ARRIVE car1 AT 10:00;\nARRIVE car1 AT 11:00;",
                         "IF FREE > 0 { ASSIGN SLOT; } ELSE { REJECT; }", 1)
        t = hata.exception.token
        self.assertEqual((t.satir, t.sutun, t.lexeme), (6, 8, "car1"))

    def test_gecersiz_cikis(self):
        for olay in ("DEPART a AT 09:00;", "ARRIVE A AT 09:00; DEPART a AT 09:01;",
                     "ARRIVE a AT 09:00; DEPART a AT 09:01; DEPART a AT 09:02;"):
            with self.subTest(olay=olay), self.assertRaisesRegex(SemanticError, "çıkış yapamaz"):
                self.kontrol(olay)

    def test_reddedilen_arac_cikamaz(self):
        with self.assertRaisesRegex(SemanticError, "çıkış yapamaz"):
            self.kontrol("ARRIVE a AT 09:00; DEPART a AT 10:00;", "REJECT;")

    def test_kapasite_ve_ret(self):
        olay = "ARRIVE a AT 10:00; ARRIVE b AT 10:05;"
        with self.assertRaisesRegex(SemanticError, "Otopark dolu"):
            self.kontrol(olay, kapasite=1)
        sonuc = self.kontrol(olay + " DEPART a AT 11:00; ARRIVE b AT 11:00;",
                             "IF FREE > 0 { ASSIGN SLOT; } ELSE { REJECT; }", 1)
        self.assertEqual(sonuc.ret_sayisi, 1)

    def test_ic_ice_kosullar(self):
        karar = """IF CAPACITY == 2 {
            IF OCCUPIED < 1 { ASSIGN SLOT; } ELSE { REJECT; }
        } ELSE { ASSIGN SLOT; }"""
        olay = "ARRIVE a AT 10:00; ARRIVE b AT 10:00;"
        self.assertEqual(self.kontrol(olay, karar, 2).ret_sayisi, 1)
        self.assertEqual(self.kontrol(olay, karar, 3).ret_sayisi, 0)

    def test_operatorler(self):
        for op, beklenen in [("<", 1), ("<=", 0), ("==", 0), ("!=", 1), (">=", 0), (">", 1)]:
            karar = f"IF FREE {op} 2 {{ ASSIGN SLOT; }} ELSE {{ REJECT; }}"
            with self.subTest(op=op):
                self.assertEqual(self.kontrol("ARRIVE a AT 10:00;", karar).ret_sayisi, beklenen)
