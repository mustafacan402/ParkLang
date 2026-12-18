import os
import unittest
from collections import Counter

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from parklang.parser import GRAMMAR, LR1
from parklang.scanner import tara
from parklang.ui import BaslangicPenceresi, ORNEKLER


class AgacTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = LR1(GRAMMAR.read_text(encoding="utf-8-sig"))
        cls.kaynak = (ORNEKLER / "01-otopark.park").read_text(encoding="utf-8")

    def denetle(self, kaynak):
        tokenlar = tara(kaynak)
        cozum = self.parser.cozumle(tokenlar)
        kok = cozum.kok
        self.assertEqual((kok.simge, kok.ilk, kok.son), ("<Program>", 0, len(tokenlar)-1))
        self.assertEqual([d.token for d in kok.gez() if d.token], tokenlar[:-1])
        self.assertEqual(Counter(d.kural for d in kok.gez() if d.kural),
                         Counter(a.hedef for a in cozum.adimlar if a.islem == "Reduce"))
        for d in kok.gez():
            if d.token:
                self.assertIs(d.token, tokenlar[d.ilk])
                self.assertEqual(d.ilk + 1, d.son)
            elif d.kural:
                sol, sag = self.parser.kurallar[d.kural]
                self.assertEqual(d.simge, sol)
                self.assertEqual(tuple(c.simge for c in d.cocuklar), sag or ("ε",))
                i = d.ilk
                for c in d.cocuklar:
                    self.assertEqual(c.ilk, i)
                    i = c.son
                self.assertEqual(d.son, i)
            else:
                self.assertEqual(d.simge, "ε")
                self.assertEqual(d.ilk, d.son)
        return kok

    def test_ornek(self):
        self.assertEqual(len(list(self.denetle(self.kaynak).gez())), 71)

    def test_bos_liste(self):
        kok = self.denetle(self.kaynak.split("ARRIVE")[0])
        self.assertEqual(kok.cocuklar[-1].cocuklar[0].simge, "ε")

    def test_ic_ice(self):
        self.denetle(self.kaynak.replace("ASSIGN SLOT;",
                     "IF OCCUPIED < 5 { ASSIGN SLOT; } ELSE { REJECT; }"))

    def test_uzun_liste(self):
        self.denetle(self.kaynak + "\nARRIVE car2 AT 12:00;\nDEPART car2 AT 12:30;" * 550)

    def test_ekran(self):
        app = QApplication.instance() or QApplication([])
        w = BaslangicPenceresi()
        self.addCleanup(w.close)
        w.show()
        panel = w.agac
        w.sonuclar.setCurrentWidget(panel)
        app.processEvents()
        dal = panel.kok.cocuklar[1]
        pos = panel.tuval.mapFromScene(panel.kutular[dal].sceneBoundingRect().center())
        QTest.mouseClick(panel.tuval.viewport(), Qt.MouseButton.LeftButton, pos=pos)
        self.assertIn(dal, panel.acik)
        self.assertEqual(w.kaynak.textCursor().selectedText(), "PRICE 50 PER HOUR;")
        self.assertIn("Reduce 3", w.kural.text())
        panel.tumu()
        self.assertEqual(len(panel.kutular), 71)
        panel.sec(next(d for d in panel.kutular if d.simge == "IDENTIFIER"))
        self.assertEqual(w.kaynak.textCursor().selectedText(), "car1")
        w.kaynak.setPlainText(self.kaynak.replace("car1", "car7"))
        self.assertIsNone(panel.kok)
        w.analiz()
        self.assertIn("car7", [d.token.lexeme for d in panel.kok.gez() if d.token])
        for ad in ("02-hatali-saat.park", "03-eksik-noktali-virgul.park"):
            w.yukle(ORNEKLER / ad)
            self.assertIsNone(panel.kok)
            self.assertFalse(w.sonuclar.isTabEnabled(w.agac_no))
            self.assertFalse(panel.tuval.scene().items())
