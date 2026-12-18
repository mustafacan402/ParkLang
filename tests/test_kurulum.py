"""Masaüstünde pencere bırakmadan başlangıç ekranını sınar."""
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication
from parklang.ui import BaslangicPenceresi, GRAMMAR, ORNEKLER


class KurulumTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_baslangic(self):
        pencere = BaslangicPenceresi()
        self.addCleanup(pencere.close)
        pencere.show()
        self.app.processEvents()
        self.assertTrue(pencere.isVisible())
        self.assertTrue(pencere.icerik.isReadOnly())
        self.assertEqual(pencere.icerik.toPlainText(), GRAMMAR.read_text(encoding="utf-8-sig"))
        self.assertIn("ε", pencere.icerik.toPlainText())

    def test_eksik_dosya(self):
        with TemporaryDirectory() as dizin:
            with self.assertRaises(FileNotFoundError):
                BaslangicPenceresi(Path(dizin) / "eksik.bnf")

    def test_tarama_ve_duzeltme(self):
        pencere = BaslangicPenceresi()
        self.addCleanup(pencere.close)
        self.assertEqual(pencere.tablo.rowCount(), 48)
        pencere.tablo.cellClicked.emit(1, 0)
        self.assertEqual(pencere.kaynak.textCursor().selectedText(), "CAPACITY")
        pencere.yukle(ORNEKLER / "02-hatali-saat.park")
        self.assertEqual(pencere.tablo.rowCount(), 0)
        self.assertIn("Satır 5, sütun 16", pencere.durum.text())
        pencere.kaynak.setPlainText("ARRIVE car1 AT 09:07;")
        pencere.analiz()
        self.assertEqual(pencere.tablo.item(0, 0).text(), "ARRIVE")
        self.assertEqual(pencere.tablo.rowCount(), 6)
        pencere.kaynak.clear()
        self.assertEqual(pencere.tablo.rowCount(), 0)

    def test_bos_dosya(self):
        with TemporaryDirectory() as dizin:
            dosya = Path(dizin) / "bos.bnf"
            dosya.write_text("  ", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "boş"):
                BaslangicPenceresi(dosya)

    def test_parser_ekrani(self):
        pencere = BaslangicPenceresi()
        self.addCleanup(pencere.close)
        self.assertEqual(pencere.iz[-1].islem, "Accept")
        pencere.yukle(ORNEKLER / "03-eksik-noktali-virgul.park")
        self.assertIn("Syntax Error", pencere.durum.text())
        self.assertEqual(pencere.kaynak.textCursor().selectedText(), "DEPART")
        self.assertEqual(pencere.iz[-1].islem, "Error")
        pencere.adimlar.cellClicked.emit(4, 0)
        self.assertIn("<ParkingDeclaration>", pencere.kural.text())
        self.assertIn("Syntax Error", pencere.durum.text())
        pencere.kaynak.setPlainText(pencere.kaynak.toPlainText().replace("09:00", "09:00;"))
        pencere.analiz()
        self.assertEqual(pencere.iz[-1].islem, "Accept")
        pencere.yukle(ORNEKLER / "02-hatali-saat.park")
        self.assertEqual(pencere.adimlar.rowCount(), 0)

    def test_calistirma(self):
        w = BaslangicPenceresi()
        self.addCleanup(w.close)
        self.assertIsNone(w.cikti.sonuc)
        w.calistir.click()
        self.assertEqual(w.cikti.sonuc.gelir, 10000)
        w.cikti.tablo.cellClicked.emit(1, 0)
        self.assertEqual(w.kaynak.textCursor().selectedText(), "DEPART car1 AT 11:00;")
        w.kaynak.setPlainText(w.kaynak.toPlainText().replace("50 PER", "80 PER"))
        self.assertFalse(w.calistir.isEnabled())
        self.assertIsNone(w.cikti.sonuc)
        w.analiz()
        w.calistir.click()
        self.assertEqual(w.cikti.sonuc.gelir, 16000)
        for ad in ("02-hatali-saat", "03-eksik-noktali-virgul", "04-tekrar-giris", "06-kapasite-asimi"):
            w.yukle(ORNEKLER / (ad + ".park"))
            self.assertFalse(w.calistir.isEnabled())
            w.calistir.click()
            self.assertIsNone(w.cikti.sonuc)
            self.assertFalse(w.sonuclar.isTabEnabled(w.cikti_no))

    def test_anlam_kontrolu(self):
        w = BaslangicPenceresi()
        self.addCleanup(w.close)
        self.assertIs(w.onayli.kok, w.agac.kok)
        for dosya, kimlik in [("04-tekrar-giris.park", "car1"), ("06-kapasite-asimi.park", "car3")]:
            w.yukle(ORNEKLER / dosya)
            self.assertIsNone(w.onayli)
            self.assertEqual(w.iz[-1].islem, "Accept")
            self.assertTrue(w.sonuclar.isTabEnabled(w.agac_no))
            self.assertIn("Semantic Error", w.durum.text())
            self.assertEqual(w.kaynak.textCursor().selectedText(), kimlik)
        w.yukle(ORNEKLER / "05-dolu-otopark.park")
        self.assertEqual((w.onayli.olay_sayisi, w.onayli.ret_sayisi), (7, 1))
        w.kaynak.clear()
        self.assertIsNone(w.onayli)
        for dosya in ["02-hatali-saat.park", "03-eksik-noktali-virgul.park"]:
            w.yukle(ORNEKLER / dosya)
            self.assertIsNone(w.onayli)
