import unittest
from collections import Counter

from parklang.parser import GRAMMAR, LR1, SyntaxHatasi
from parklang.scanner import tara


class ParserTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = LR1(GRAMMAR.read_text(encoding="utf-8-sig"))
        cls.kaynak = (GRAMMAR.parents[1] / "ornekler/01-otopark.park").read_text(encoding="utf-8")

    def test_ornek(self):
        adimlar = self.p.ayristir(tara(self.kaynak))
        self.assertEqual(Counter(a.islem for a in adimlar), {"Shift": 47, "Reduce": 23, "Accept": 1})
        self.assertEqual(adimlar[-1].islem, "Accept")
        self.assertEqual(adimlar[-2].hedef, 1)

    def test_bos_olay_listesi(self):
        self.assertEqual(self.p.first["<EventList>"], {"ARRIVE", "DEPART", "ε"})
        adimlar = self.p.ayristir(tara(self.kaynak.split("ARRIVE")[0]))
        self.assertEqual(adimlar[-3].hedef, 22)

    def test_yanlis_sira_ve_eksik_dal(self):
        for metin in ["", self.kaynak.replace("} ELSE {", ""),
                      self.kaynak.replace("PRICE", "WHEN"), self.kaynak + "}"]:
            with self.subTest(metin=metin), self.assertRaises(SyntaxHatasi):
                self.p.ayristir(tara(metin))

    def test_eksik_noktali_virgul(self):
        with self.assertRaises(SyntaxHatasi) as hata:
            self.p.ayristir(tara(self.kaynak.rstrip()[:-1]))
        self.assertEqual(hata.exception.beklenen, ["SEMICOLON"])
        self.assertEqual(hata.exception.token.tur, "EOF")

    def test_lr1_cekirdekleri_birlestirmez(self):
        # Aynı LR(0) çekirdeğini taşıyan iki durum birleştirilirse çakışma doğar.
        p = LR1("""<Program> ::= A <X> D
                   <Program> ::= B <X> E
                   <Program> ::= A <Y> E
                   <Program> ::= B <Y> D
                   <X> ::= C
                   <Y> ::= C""")
        self.assertIn(frozenset({(5, 1, "D"), (6, 1, "E")}), p.durumlar)
        self.assertIn(frozenset({(5, 1, "E"), (6, 1, "D")}), p.durumlar)

    def test_shift_reduce(self):
        with self.assertRaisesRegex(ValueError, "Shift/Reduce"):
            LR1("<Program> ::= <Program> <Program>\n<Program> ::= A")

    def test_reduce_reduce(self):
        with self.assertRaisesRegex(ValueError, "Reduce/Reduce"):
            LR1("<Program> ::= <X>\n<Program> ::= <Y>\n<X> ::= A\n<Y> ::= A")
