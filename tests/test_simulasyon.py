"""Görsel oynatma ve Interpreter günlüğünün tutarlılığı."""
import os
import unittest

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication
from parklang.ui import BaslangicPenceresi, ORNEKLER
from parklang.otopark import ret_konumu


class SimulasyonTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.w = BaslangicPenceresi()
        self.addCleanup(self.w.close)
        self.s = self.w.sim
        self.addCleanup(self.s.dur)

    def yukle(self, ad):
        self.w.yukle(ORNEKLER / ad)
        self.w.calistir.click()

    def test_oynatma_ve_sarma(self):
        self.yukle("05-dolu-otopark.park")
        self.assertTrue(self.s.saat.isActive())
        self.s.oynat.click()
        self.assertFalse(self.s.saat.isActive())
        self.s.ileri.click()
        self.assertEqual(self.s.harita.park, {1: "car1"})
        self.s.cubuk.setValue(3)
        self.assertIn("reddedildi", self.s.bilgi.text())
        self.assertEqual(self.s.harita.park, {1: "car1", 2: "car2"})
        self.s.git(5)
        self.assertEqual(self.s.harita.park, {1: "car3", 2: "car2"})
        self.s.geri.click()
        self.assertEqual(self.s.harita.park, {2: "car2"})
        self.assertIn("100,00 TL", self.s.degerler[-1].text())
        self.s.git(7)
        self.assertEqual(self.s.harita.park, {})
        self.assertIn("250,00 TL", self.s.degerler[-1].text())
        self.s.oynat.click()
        self.assertEqual(self.s.indis, 0)
        self.assertTrue(self.s.saat.isActive())
        self.s.bas.click()
        self.assertFalse(self.s.saat.isActive())
        self.assertIsNone(self.s.harita.hareket)

    def test_ret_araci_seritte_bekler(self):
        self.yukle("05-dolu-otopark.park")
        self.s.git(2)
        self.s.oynat.click()
        self.assertEqual(self.s.harita.hareket.arac, "car3")
        self.assertEqual(self.s.hareket_ms, 3600)
        self.assertLess(ret_konumu(600, 0), 0)
        self.assertTrue(0 < ret_konumu(600, .15) < 300)
        for t in (.34, .5, .66):
            self.assertEqual(ret_konumu(600, t), 300)
        self.assertTrue(300 < ret_konumu(600, .85) < 600)
        self.assertGreater(ret_konumu(600, 1), 600)
        self.s.sure = 1800
        self.s.kare()
        self.assertEqual(self.s.indis, 2)
        self.assertEqual(self.s.harita.park, {1: "car1", 2: "car2"})
        self.s.sure = 3600
        self.s.kare()
        self.assertEqual(self.s.indis, 3)
        self.assertIsNone(self.s.harita.hareket)
        self.assertEqual(self.s.harita.park, {1: "car1", 2: "car2"})

    def test_her_olayda_ileri_geri(self):
        self.yukle("08-sunum.park")
        sonuc = self.w.cikti.sonuc
        for i, kayit in enumerate(sonuc.kayitlar, 1):
            self.s.git(i)
            self.assertEqual(len(self.s.harita.park), kayit.dolu)
            secimler = self.w.kaynak.extraSelections()
            self.assertEqual(secimler[0].cursor.selectedText(),
                             self.w.kaynak.document().findBlockByNumber(
                                 kayit.olay.cocuklar[0].token.satir-1).text())
        self.assertEqual(self.s.harita.park, dict(sonuc.park))
        self.assertEqual(sonuc.gelir, 23750)
        for i in reversed(range(len(sonuc.kayitlar))):
            self.s.git(i)
            self.assertEqual(len(self.s.harita.park), sonuc.kayitlar[i-1].dolu if i else 0)

    def test_dosya_ve_metin_degisimi(self):
        self.yukle("07-dakika-hesabi.park")
        self.w.sonuclar.setCurrentWidget(self.w.cikti)
        self.assertFalse(self.s.saat.isActive())
        self.w.kaynak.clear()
        self.assertFalse(self.w.sonuclar.isTabEnabled(self.w.sim_no))
        self.assertEqual(self.s.kayitlar, ())
        self.assertFalse(self.w.kaynak.extraSelections())
        self.yukle("01-otopark.park")
        self.yukle("06-kapasite-asimi.park")
        self.assertFalse(self.s.saat.isActive())
        self.assertFalse(self.w.sonuclar.isTabEnabled(self.w.sim_no))

    def test_bos_otopark(self):
        self.w.kaynak.setPlainText(self.w.kaynak.toPlainText().split("ARRIVE")[0])
        self.w.analiz()
        self.w.calistir.click()
        self.assertFalse(self.s.oynat.isEnabled())
        self.assertIn("Araç olayı yok", self.s.bilgi.text())

    def test_ikinci_sayfa(self):
        giris = self.w.kaynak.toPlainText().split("ARRIVE")[0].replace("12;", "13;")
        self.w.kaynak.setPlainText(giris + "".join(f"ARRIVE a{i} AT 10:00;" for i in range(13)))
        self.w.analiz()
        self.w.calistir.click()
        self.s.git(13)
        self.assertEqual(self.s.harita.sayfa, 1)
        self.assertEqual(self.s.harita.park[13], "a12")
        self.s.sayfa_geri.click()
        self.assertEqual(self.s.harita.sayfa, 0)
        self.s.sayfa_ileri.click()
        self.assertEqual(self.s.harita.sayfa, 1)
        self.s.git(0)
        self.assertEqual(self.s.harita.park, {})
