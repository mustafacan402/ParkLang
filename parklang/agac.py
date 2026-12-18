"""Parse Tree için yakınlaştırılabilir, soldan sağa dal görünümü."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QGraphicsScene, QGraphicsView, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from .parser import Dugum


class Tuval(QGraphicsView):
    secildi = Signal(object)

    def __init__(self):
        super().__init__()
        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setBackgroundBrush(QColor("#f7fafb"))
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.baslangic = None

    def yakinlastir(self, oran):
        mevcut = self.transform().m11()
        yeni = min(3, max(min(mevcut, 0.1), mevcut * oran))
        self.scale(yeni / mevcut, yeni / mevcut)

    def wheelEvent(self, olay):
        self.yakinlastir(1.18 if olay.angleDelta().y() > 0 else 1 / 1.18)
        olay.accept()

    def mousePressEvent(self, olay):
        if olay.button() == Qt.MouseButton.LeftButton:
            self.baslangic = olay.position().toPoint()
        super().mousePressEvent(olay)

    def mouseReleaseEvent(self, olay):
        super().mouseReleaseEvent(olay)
        son = olay.position().toPoint()
        if self.baslangic is not None and (son - self.baslangic).manhattanLength() < 5:
            nesne = self.itemAt(son)
            if nesne and nesne.data(0) is not None:
                self.secildi.emit(nesne.data(0))
        self.baslangic = None


class AgacPaneli(QWidget):
    secildi = Signal(object)

    def __init__(self):
        super().__init__()
        self.tuval = Tuval()
        self.tuval.secildi.connect(self.sec)
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(0, 6, 0, 0)
        ust = QHBoxLayout()
        for ad, islem in [("Özet", self.ozet), ("Tümünü aç", self.tumu),
                          ("Sığdır", self.sigdir), ("−", lambda: self.tuval.yakinlastir(0.8)),
                          ("+", lambda: self.tuval.yakinlastir(1.25))]:
            dugme = QPushButton(ad)
            dugme.setStyleSheet("padding: 5px 10px;")
            dugme.clicked.connect(islem)
            ust.addWidget(dugme)
        ust.addStretch()
        duzen.addLayout(ust)
        duzen.addWidget(self.tuval, 1)
        self.ipucu = QLabel("Dala tıklayarak açın. Boş alandan sürükleyin. Tekerlekle yakınlaşın.")
        self.ipucu.setWordWrap(True)
        duzen.addWidget(self.ipucu)
        self.yukle(None)

    def yukle(self, kok: Dugum | None):
        self.kok = kok
        self.ozet()

    def ozet(self):
        self.acik = {self.kok, self.kok.cocuklar[0]} if self.kok else set()
        self.ciz()
        self.sigdir()

    def tumu(self):
        if self.kok:
            self.acik = {d for d in self.kok.gez() if d.cocuklar}
            self.ciz()
            self.sigdir()

    def showEvent(self, olay):
        super().showEvent(olay)
        self.sigdir()

    def sigdir(self):
        self.tuval.resetTransform()
        if self.kok:
            self.tuval.fitInView(self.tuval.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)
            if self.tuval.transform().m11() > 1.2:
                self.tuval.resetTransform()
                self.tuval.scale(1.2, 1.2)

    def sec(self, dugum):
        if dugum.cocuklar:
            self.acik.symmetric_difference_update({dugum})
            self.ciz()
            self.tuval.ensureVisible(self.kutular[dugum])
        self.secildi.emit(dugum)

    def ciz(self):
        sahne = self.tuval.scene()
        sahne.clear()
        self.kutular = {}
        if not self.kok:
            return
        # Önce görünür dalları topla. Her seviyede en geniş etiket kadar yer ayır.
        gorunen = []
        genislik = {}
        bekleyen = [(self.kok, 0)]
        while bekleyen:
            d, seviye = bekleyen.pop()
            if d.cocuklar:
                yazi = ("−  " if d in self.acik else "+  ") + d.simge[1:-1]
                renk, kalem = ("#14354b" if d is self.kok else "#006c65"), "#ffffff"
            elif d.token:
                yazi = d.simge
                if d.token.lexeme != d.simge:
                    yazi += "   " + d.token.lexeme
                renk, kalem = "#dceafb", "#193f70"
            else:
                yazi, renk, kalem = "ε", "#ffebce", "#814306"
            etiket = sahne.addSimpleText(yazi, QFont("Segoe UI", 10, QFont.Weight.DemiBold))
            etiket.setBrush(QColor(kalem))
            w = etiket.boundingRect().width() + 24
            genislik[seviye] = max(genislik.get(seviye, 0), w)
            gorunen.append((d, seviye, etiket, w, renk))
            if d in self.acik:
                bekleyen.extend((c, seviye + 1) for c in reversed(d.cocuklar))

        x = [0]
        for w in genislik.values():
            x.append(x[-1] + w + 34)
        # Yaprakların sırasını koru, ebeveyni ilk ve son çocuğun ortasına koy.
        y = {}
        satir = 0
        for d, *_ in gorunen:
            if d not in self.acik:
                y[d] = satir
                satir += 46
        for d, seviye, etiket, w, renk in reversed(gorunen):
            sol = x[seviye]
            if d in self.acik:
                y[d] = (y[d.cocuklar[0]] + y[d.cocuklar[-1]]) / 2
                ara = x[seviye + 1] - 17
                for c in d.cocuklar:
                    yol = QPainterPath()
                    yol.moveTo(sol + w, y[d])
                    yol.lineTo(ara, y[d])
                    yol.lineTo(ara, y[c])
                    yol.lineTo(x[seviye + 1], y[c])
                    sahne.addPath(yol, QPen(QColor("#83a3b4"), 1.5)).setZValue(-1)
            sekil = QPainterPath()
            sekil.addRoundedRect(sol, y[d]-16, w, 32, 7, 7)
            kutu = sahne.addPath(sekil, QPen(Qt.PenStyle.NoPen), QColor(renk))
            self.kutular[d] = kutu
            etiket.setZValue(1)
            etiket.setPos(sol+12, y[d]-etiket.boundingRect().height()/2)
            for nesne in (kutu, etiket):
                nesne.setData(0, d)
                nesne.setCursor(Qt.CursorShape.PointingHandCursor)
        sahne.setSceneRect(sahne.itemsBoundingRect().adjusted(-14, -14, 14, 14))
