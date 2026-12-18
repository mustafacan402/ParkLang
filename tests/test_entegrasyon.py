"""Dosya seçiminden Interpreter ve simülasyona kadar aynı pencereyi sınar."""
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication, QFileDialog

from parklang.ui import BaslangicPenceresi, ORNEKLER


class EntegrasyonTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.w = BaslangicPenceresi()
        self.addCleanup(self.w.close)
        self.addCleanup(self.w.sim.dur)
        self.w.show()
        self.app.processEvents()

    def test_harici_dosya(self):
        # Yalnızca Windows dosya seçicisinin cevabı taklit edilir.
        kaynak = """PARKING CAPACITY 2;
PRICE 40 PER HOUR;
WHEN ENTER {
  IF FREE > 1 { ASSIGN SLOT; } ELSE { REJECT; }
}
WHEN EXIT { CALCULATE FEE; RELEASE SLOT; }
ARRIVE mavi_7 AT 09:00;
ARRIVE beyaz AT 09:10;
DEPART mavi_7 AT 09:45;
ARRIVE beyaz AT 09:45;"""
        w = self.w
        with TemporaryDirectory() as klasor:
            yol = Path(klasor) / "Öğrenci örneği.txt"
            yol.write_bytes(kaynak.replace("\n", "\r\n").encode("utf-8-sig"))
            with patch.object(QFileDialog, "getOpenFileName", return_value=(str(yol), "")):
                w.dosya_sec()
        self.assertEqual(w.sekmeler.tabText(0), yol.name)
        self.assertEqual(w.kaynak.toPlainText(), kaynak)
        self.assertEqual(w.iz[-1].islem, "Accept")
        self.assertIs(w.agac.kok, w.onayli.kok)
        self.assertEqual([d.token for d in w.agac.kok.gez() if d.token], w.tokenlar[:-1])
        self.assertIsNone(w.cikti.sonuc)
        w.calistir.click()
        self.assertIs(w.sim.kayitlar, w.cikti.sonuc.kayitlar)
        self.assertEqual([k.islem for k in w.sim.kayitlar], ["Giriş", "Ret", "Çıkış", "Giriş"])
        w.sim.git(4)
        self.assertEqual(w.sim.harita.park, {1: "beyaz"})
        self.assertEqual(w.cikti.tablo.item(2, 5).text(), "30,00 TL")
        self.assertIn("30,00 TL", w.sim.degerler[-1].text())

    def test_olay_kaynak_eslesmesi(self):
        w = self.w
        w.yukle(ORNEKLER / "05-dolu-otopark.park")
        w.calistir.click()
        w.sim.git(5)
        w.sonuclar.setCurrentWidget(w.cikti)
        self.assertEqual(w.cikti.tablo.currentRow(), 4)
        w.cikti.tablo.cellClicked.emit(2, 0)
        satir = "ARRIVE car3 AT 10:00;"
        self.assertEqual(w.kaynak.textCursor().selectedText(), satir)
        w.sonuclar.setCurrentWidget(w.sim)
        self.assertFalse(w.kaynak.textCursor().hasSelection())
        vurgu = w.kaynak.extraSelections()
        self.assertEqual(vurgu[0].cursor.selectedText(), satir)
        self.assertEqual(w.sim.indis, 3)
        self.assertEqual(w.sim.harita.park, {1: "car1", 2: "car2"})
        self.assertIn("0,00 TL", w.sim.degerler[-1].text())
        self.assertIn("250,00 TL", w.cikti.ozet.text())

    def test_hata_sonrasi_temiz_baslangic(self):
        w = self.w
        for hata, ad in [("Lexical", "02-hatali-saat"), ("Syntax", "03-eksik-noktali-virgul"),
                         ("Semantic", "04-tekrar-giris"), ("Semantic", "06-kapasite-asimi")]:
            with self.subTest(dosya=ad):
                w.yukle(ORNEKLER / "08-sunum.park")
                w.calistir.click()
                w.sim.git(10)
                w.sim.oynat.click()
                self.assertTrue(w.sim.saat.isActive())
                w.yukle(ORNEKLER / (ad + ".park"))
                self.assertIn(hata + " Error", w.durum.text())
                self.assertFalse(w.sim.saat.isActive())
                self.assertFalse(w.sim.harita.park)
                self.assertFalse(w.sim.kayitlar)
                self.assertEqual(w.sim.cubuk.maximum(), 0)
                self.assertTrue(all(not x.text() for x in w.sim.degerler))
                self.assertFalse(w.sim.bilgi.text())
                self.assertEqual(w.cikti.tablo.rowCount(), 0)
                self.assertIsNone(w.onayli)
                self.assertEqual(w.agac.kok is not None, hata == "Semantic")
                with patch("parklang.ui.calistir") as yorumla:
                    w.calistir.click()
                    w.yorumla()
                    yorumla.assert_not_called()
        w.yukle(ORNEKLER / "01-otopark.park")
        w.calistir.click()
        w.sim.git(2)
        self.assertEqual(w.cikti.sonuc.gelir, 10000)
        self.assertIn("100,00 TL", w.sim.degerler[-1].text())

    def test_kural_degistirme(self):
        w = self.w
        w.yukle(ORNEKLER / "07-dakika-hesabi.park")
        w.calistir.click()
        self.assertEqual(w.cikti.sonuc.bos, 1)
        w.kaynak.setPlainText(w.kaynak.toPlainText().replace("FREE > 0", "FREE > 2"))
        self.assertFalse(w.calistir.isEnabled())
        self.assertIsNone(w.cikti.sonuc)
        self.assertIsNone(w.agac.kok)
        w.analiz()
        w.calistir.click()
        w.sim.git(4)
        self.assertEqual(w.cikti.sonuc.bos, 2)
        self.assertEqual(w.cikti.sonuc.kayitlar[1].islem, "Ret")
        self.assertEqual(w.sim.harita.park, {1: "car3"})

    def test_dosya_secimi_iptali(self):
        w = self.w
        w.calistir.click()
        onceki = w.cikti.sonuc
        with patch.object(QFileDialog, "getOpenFileName", return_value=("", "")):
            w.dosya_sec()
        self.assertFalse(w.sim.saat.isActive())
        self.assertIs(w.cikti.sonuc, onceki)
        w.sim.oynat.click()
        self.assertTrue(w.sim.saat.isActive())
