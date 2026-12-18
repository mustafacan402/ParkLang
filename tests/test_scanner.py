import unittest
from pathlib import Path

from parklang.scanner import LexicalError, Token, tara


class ScannerTesti(unittest.TestCase):
    def test_grammar_uyumu(self):
        bnf = Path(__file__).resolve().parents[1] / "grammar" / "ParkLang.bnf"
        beklenen = {s for satir in bnf.read_text(encoding="utf-8").splitlines()
                    if "::=" in satir for s in satir.split() if s.isalpha() and s.isupper()}
        ornek = """PARKING CAPACITY 12; PRICE 50 PER HOUR; WHEN ENTER EXIT IF ELSE
                   FREE OCCUPIED ASSIGN SLOT REJECT CALCULATE FEE RELEASE ARRIVE
                   DEPART AT car1 09:00 {} < <= == != >= >"""
        self.assertEqual({t.tur for t in tara(ornek)}, beklenen | {"EOF"})

    def test_konum(self):
        self.assertEqual(tara("ARRIVE car1 AT 09:00;"), [
            Token("ARRIVE", "ARRIVE", 1, 1), Token("IDENTIFIER", "car1", 1, 8),
            Token("AT", "AT", 1, 13), Token("TIME", "09:00", 1, 16),
            Token("SEMICOLON", ";", 1, 21), Token("EOF", "", 1, 22)])

    def test_satir_sonu(self):
        for son in ("\r\n", "\r", "\n"):
            self.assertEqual(tara("IF" + son + "\t  x")[1], Token("IDENTIFIER", "x", 2, 4))

    def test_bos_girdi(self):
        self.assertEqual(tara(""), [Token("EOF", "", 1, 1)])

    def test_adlar(self):
        self.assertEqual([t.tur for t in tara("FREE FREE1 free car_2")],
                         ["FREE", "IDENTIFIER", "IDENTIFIER", "IDENTIFIER", "EOF"])

    def test_operatorler(self):
        self.assertEqual([t.tur for t in tara("< <= == != >= >")],
                         ["LT", "LE", "EQ", "NE", "GE", "GT", "EOF"])

    def test_sayilar(self):
        self.assertEqual([t.tur for t in tara("0 12 1234 00:00 25:85")],
                         ["NUMBER", "NUMBER", "NUMBER", "TIME", "TIME", "EOF"])

    def test_bozuk_saat(self):
        for s in ("9:10", "09:7", "09:", "09:000", "111:12", "00::00", "09:00:20"):
            with self.subTest(s=s), self.assertRaises(LexicalError) as hata:
                tara("\nAT " + s)
            self.assertEqual((hata.exception.satir, hata.exception.sutun), (2, 4))

    def test_gecersiz_karakter(self):
        for s in ("@", "_", "!", "=", "-", "ç"):
            with self.subTest(s=s), self.assertRaises(LexicalError) as hata:
                tara(" \r\n  " + s)
            self.assertEqual((hata.exception.satir, hata.exception.sutun), (2, 3))
