"""Interpreter sonuçları ve kaynak dosyaya bağlı olay günlüğü."""
from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QHeaderView, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from .interpreter import Sonuc


def para(kurus):
    return f"{kurus // 100},{kurus % 100:02} TL"


class CiktiPaneli(QWidget):
    secildi = Signal(int)

    def __init__(self):
        super().__init__()
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(0, 8, 0, 0)
        self.ozet = QLabel()
        self.ozet.setWordWrap(True)
        self.ozet.setStyleSheet("background: #e0f3ed; color: #00594f; padding: 12px; "
                               "border-radius: 6px; font: bold 12pt 'Segoe UI';")
        duzen.addWidget(self.ozet)
        self.tablo = QTableWidget(0, 7)
        self.tablo.setHorizontalHeaderLabels(["Saat", "Araç", "İşlem", "Yer", "Süre", "Ücret", "Dolu"])
        self.tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tablo.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tablo.verticalHeader().hide()
        self.tablo.setAlternatingRowColors(True)
        self.tablo.setShowGrid(False)
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.tablo.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tablo.horizontalHeader().setMinimumSectionSize(58)
        for j, genislik in [(0, 70), (2, 74), (3, 60), (4, 84), (5, 106), (6, 68)]:
            self.tablo.setColumnWidth(j, genislik)
        self.tablo.cellClicked.connect(self.olay_sec)
        self.tablo.setToolTip("Simülasyonu olayın sonuna taşımak için satıra tıklayın.")
        duzen.addWidget(self.tablo, 1)
        self.park = QLabel()
        self.park.setWordWrap(True)
        duzen.addWidget(self.park)
        self.temizle()

    def temizle(self):
        self.sonuc = None
        self.ozet.clear()
        self.park.clear()
        self.tablo.setRowCount(0)

    def olay_sec(self, satir, _sutun):
        self.secildi.emit(satir)

    def satir_goster(self, satir):
        if 0 <= satir < self.tablo.rowCount():
            self.tablo.setCurrentCell(satir, 0)
            self.tablo.selectRow(satir)
            self.tablo.scrollToItem(self.tablo.item(satir, 0))
        else:
            self.tablo.setCurrentCell(-1, -1)
            self.tablo.clearSelection()

    def goster(self, sonuc: Sonuc):
        self.temizle()
        self.sonuc = sonuc
        self.ozet.setText(f"Toplam gelir  {para(sonuc.gelir)}     /     Dolu  {len(sonuc.park)}"
                          f"     /     Boş  {sonuc.bos}     /     Kapasite  {sonuc.kapasite}")
        self.tablo.setRowCount(len(sonuc.kayitlar))
        renkler = {"Giriş": "#006c65", "Ret": "#a1400f", "Çıkış": "#23569f"}
        for i, k in enumerate(sonuc.kayitlar):
            sutunlar = (k.saat, k.arac, k.islem, f"{k.yer:02}" if k.yer else "—",
                        f"{k.sure} dk" if k.sure is not None else "—",
                        para(k.ucret) if k.ucret is not None else "—",
                        f"{k.dolu}/{sonuc.kapasite}")
            for j, metin in enumerate(sutunlar):
                hucre = QTableWidgetItem(metin)
                hucre.setToolTip(f"{metin}  ·  Toplam gelir {para(k.gelir)}")
                if j == 2:
                    hucre.setForeground(QColor(renkler[k.islem]))
                self.tablo.setItem(i, j, hucre)
        for j in (3, 4, 5, 6):
            genislik = max((self.tablo.fontMetrics().horizontalAdvance(self.tablo.item(i, j).text())
                             for i in range(self.tablo.rowCount())), default=0)
            self.tablo.setColumnWidth(j, max(self.tablo.columnWidth(j), genislik + 22))
        self.tablo.scrollToTop()
        if not sonuc.kayitlar:
            self.park.setText("Dosyada araç olayı yok. Otopark boş.")
        elif sonuc.park:
            self.park.setText("Park hâlindeki araçlar    " + "    ·    ".join(
                f"{yer:02} - {arac}" for yer, arac in sonuc.park))
        else:
            self.park.setText("Otopark boş.")
