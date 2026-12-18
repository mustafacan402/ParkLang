"""Park yerlerini ve hareket eden araçları Qt ile üstten çizer."""
from math import sin, pi

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget


def ret_konumu(en, oran):
    # İlk üçte birde frenle, ortada bekle, son üçte birde hızlan.
    t = max(0.0, min(1.0, oran)) * 3
    uzaklik = en / 2 + 55
    return en / 2 + uzaklik * (max(0, t - 2)**2 - max(0, 1 - t)**2)


def kutu(p, x, y, w, h, renk, r=0, kenar=None):
    p.setPen(QPen(QColor(kenar), 1.6) if kenar else Qt.PenStyle.NoPen)
    p.setBrush(QColor(renk) if isinstance(renk, str) else renk)
    p.drawRoundedRect(QRectF(x, y, w, h), r, r)


def yazi(p, x, y, w, h, metin, boy, renk):
    font = QFont("Segoe UI")
    font.setPixelSize(boy)
    font.setWeight(QFont.Weight.Bold)
    p.setFont(font)
    p.setPen(QColor(renk))
    kisa = p.fontMetrics().elidedText(metin, Qt.TextElideMode.ElideRight, int(w))
    p.drawText(QRectF(x, y, w, h), Qt.AlignmentFlag.AlignCenter, kisa)


def arac_ciz(p, x, y, aci, ad):
    p.save()
    p.translate(x, y)
    p.rotate(aci)
    renkler = ["#56acf9", "#f8b643", "#ee6f5b", "#ad94ff", "#5fdac0", "#e0ecf7"]
    boya = QColor(renkler[sum(map(ord, ad)) % len(renkler)])
    kaporta = QLinearGradient(-22, 0, 22, 0)
    for yer, parlaklik in [(0, 74), (.15, 117), (.44, 105), (.85, 95), (1, 67)]:
        kaporta.setColorAt(yer, boya.lighter(parlaklik))
    kutu(p, -21, -39, 48, 89, "#7404111d", 14)
    for yon in (-1, 1):
        for aks in (-25, 23):
            kutu(p, 21*yon-3, aks-8, 6, 16, "#0c1723", 2)
        kutu(p, 23*yon-4, -16, 8, 6, boya, 3)
    kutu(p, -22, -44, 44, 88, kaporta, 12)
    kutu(p, -19, -26, 38, 57, "#122634", 9)
    kutu(p, -16, -24, 32, 13, "#34556a", 5)
    kutu(p, -15, 19, 30, 9, "#304e62", 4)
    kutu(p, -15, -10, 30, 28, kaporta, 6)
    kutu(p, -12, -8, 24, 3, "#50ffffff", 1.5)
    kutu(p, -8, -43, 16, 3, "#233443", 1)
    for x0 in (-17, 8):
        kutu(p, x0, -41, 9, 5, "#fff5d3", 2)
        kutu(p, x0, 37, 9, 4, "#fb5149", 2)
    p.restore()


class Otopark(QWidget):
    SAYFA = 12

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(180)
        self.kapasite = 0
        self.park = {}
        self.sayfa = 0
        self.hareket = None
        self.oran = 0

    def paintEvent(self, _):
        if not self.kapasite:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        alan = QPainterPath()
        alan.addRoundedRect(QRectF(self.rect()), 12, 12)
        p.setClipPath(alan)
        p.fillRect(self.rect(), QColor("#203245"))
        ilk = self.sayfa * self.SAYFA + 1
        adet = min(self.SAYFA, self.kapasite - ilk + 1)
        iki_sira = adet > 6
        sutun = (adet + 1)//2 if iki_sira else adet
        boy = 414 if iki_sira else 286
        olcek = min(self.width() / (max(3, sutun)*102 + 102), self.height() / boy)
        en = self.width() / olcek
        p.scale(olcek, olcek)
        p.translate(0, (self.height()/olcek - boy)/2)
        merkez = 207
        aralik = min(134, (en-100)/sutun)
        yol = QLinearGradient(0, merkez-45, 0, merkez+45)
        yol.setColorAt(0, QColor("#142231"))
        yol.setColorAt(.5, QColor("#1a2b3b"))
        yol.setColorAt(1, QColor("#142231"))
        kutu(p, 0, merkez-44, en, 88, yol)
        for x in range(92, int(en)-94, 47):
            kutu(p, x, merkez-1.5, 23, 3, "#577084", 1)
        for x in (en*.28, en*.72):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#95acba"))
            p.drawPolygon(QPolygonF([QPointF(x+dx, merkez+dy) for dx, dy in
                                      [(-11,-11),(-2,-11),(10,0),(-2,11),(-11,11),(1,0)]]))
        for x, isim in [(8, "GİRİŞ"), (en-80, "ÇIKIŞ")]:
            kutu(p, x, merkez-14, 72, 28, "#2a4356", 5)
            yazi(p, x, merkez-14, 72, 28, isim, 13, "#d8eaf1")

        # Park sıralarının uçlarında bitki adaları ve şeritli bordürler.
        for y in ([82, 332] if iki_sira else [82]):
            for x in (24, en-24):
                kutu(p, x-15, y-68, 30, 136, "#132634", 14, "#486073")
                for dy in (-46, 0, 46):
                    kutu(p, x-14, y+dy-13, 28, 28, "#14605b", 14)
                    kutu(p, x-13, y+dy-14, 24, 23, "#288274", 12)
                    kutu(p, x-9, y+dy-12, 13, 10, "#48ab88", 5)
        if not iki_sira:
            for x in range(6, int(en), 44):
                kutu(p, x, 264, 26, 5, "#d4ad59", 2)

        hedef = None
        for j in range(adet):
            nr = ilk + j
            sira, kolon = divmod(j, sutun)
            uzunluk = adet - sutun if sira else sutun
            x = en/2 + (kolon - (uzunluk-1)/2)*aralik
            y = 332 if sira else 82
            ad = self.park.get(nr)
            if self.hareket and self.hareket.yer == nr:
                hedef = (x, y)
                if self.hareket.islem == "Çıkış":
                    ad = None
            w = aralik - 10
            renk = "#ff997b" if ad else "#53d5b9"
            kutu(p, x-w/2, y-69, w, 138, "#493842" if ad else "#193e42", 8, renk)
            # Yer numarası ve kimlik, renk bilgisinden bağımsız da okunabilir.
            yazi(p, x-w/2, y-68, w, 22, f"{nr:02}", 14, renk)
            if ad:
                arac_ciz(p, x, y, 180*sira, ad)
            else:
                kutu(p, x-17, y-17, 34, 34, "#225654", 17)
                yazi(p, x-17, y-17, 34, 34, "P", 20, "#76cfbb")
            yazi(p, x-w/2+3, y+45, w-6, 22, ad or "BOŞ", 14, "#fff2e8" if ad else renk)
        if self.hareket and self.hareket.islem == "Ret":
            self.ret_ciz(p, en, merkez)
        elif hedef:
            self.hareket_ciz(p, en, merkez, *hedef)
        p.end()

    def ret_ciz(self, p, en, merkez):
        x = ret_konumu(en, self.oran)
        bekliyor = 1/3 <= self.oran <= 2/3
        arac_ciz(p, x, merkez - 7, 90, self.hareket.arac)
        if bekliyor:
            for dy in (-12, 12):
                kutu(p, x-48, merkez-7+dy-6, 12, 12, "#70ff3939", 6)
                kutu(p, x-42, merkez-7+dy-4, 5, 8, "#ff3939", 2)
            durum = "DOLU" if len(self.park) == self.kapasite else "RET"
            kutu(p, x-60, merkez+20, 120, 23, "#ffcd83", 6)
            yazi(p, x-56, merkez+20, 112, 23, f"{self.hareket.arac}  ·  {durum}", 13, "#482710")

    def hareket_ciz(self, p, en, merkez, x, y):
        giris = self.hareket.islem == "Giriş"
        yon = 1 if y > merkez else -1
        rota = QPainterPath()
        if giris:
            rota.moveTo(-50, merkez)
            rota.lineTo(x-53, merkez)
            rota.quadTo(x, merkez, x, merkez+yon*53)
            rota.lineTo(x, y)
        else:
            # Araç önce geri çıkar, şeride dönüp sağdaki çıkıştan ilerler.
            rota.moveTo(x, y)
            rota.lineTo(x, merkez+yon*52)
            rota.quadTo(x, merkez, x-52, merkez)
            rota.lineTo(en+50, merkez)
        t = .5 - .5 * sin(pi*(.5-self.oran))
        konum = rota.percentAtLength(t*rota.length())
        nokta = rota.pointAtPercent(konum)
        geri = not giris and nokta.y() != merkez
        aci = 90 - rota.angleAtPercent(konum) + (180 if geri else 0)
        arac_ciz(p, nokta.x(), nokta.y(), aci, self.hareket.arac)
