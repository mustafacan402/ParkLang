"""Kaynak metin, Scanner sonuçları ve Grammar görünümü."""
from pathlib import Path

from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QHeaderView, QLabel, QMessageBox, QPlainTextEdit,
    QPushButton, QSplitter, QTableWidget, QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget,
)

from .scanner import LexicalError, tara
from .parser import GRAMMAR, LR1, SyntaxHatasi
from .agac import AgacPaneli
from .semantic import SemanticError, denetle
from .interpreter import calistir
from .cikti import CiktiPaneli
from .simulasyon import Simulasyon
from .editor import Editor

ORNEKLER = GRAMMAR.parents[1] / "ornekler"


class BaslangicPenceresi(QWidget):
    def __init__(self, dosya: Path = GRAMMAR):
        super().__init__()
        metin = dosya.read_text(encoding="utf-8-sig")
        if not metin.strip():
            raise ValueError(f"{dosya.name} boş.")

        self.parser = LR1(metin)
        self.setWindowTitle("ParkLang | Akıllı otopark simülasyonu")
        self.resize(1230, 760)
        self.setStyleSheet("""
            QWidget { background: #f3f7f8; color: #153044; font: 10pt "Segoe UI"; }
            QLabel#baslik { font: bold 21pt "Segoe UI"; }
            QLabel#logo { background:#006c65; color:white; border-radius:10px; font:bold 19pt "Segoe UI"; padding:0px 12px 3px; }
            QPushButton { background: white; border: 1px solid #b9ced3; padding: 9px 16px;
                          border-radius: 5px; font-weight: bold; }
            QPushButton:hover { background: #e3f5ef; }
            QPushButton#tara { background: #006c65; color: white; }
            QPushButton#tara:hover { background: #00544e; }
            QPushButton#calistir { background: #153044; color: white; }
            QPushButton#calistir:hover { background: #235370; }
            QPushButton#calistir:disabled { background: #e1eaee; color: #667985; }
            QTabWidget::pane { border: none; }
            QTabBar::tab { background: transparent; padding: 9px 10px; color: #476075; border-bottom:2px solid #dce6ed; }
            QTabBar::tab:selected { color: #006c65; border-bottom: 2px solid #006c65; font-weight:600; }
            QTabBar::tab:disabled { color:#8293a0; }
            QTabBar::tab:hover { background:#e4f0f1; }
            QSplitter::handle { background:transparent; }
            QTableWidget { background: white; alternate-background-color: #edf4f6; border: none;
                           selection-background-color: #b2e7df; selection-color: #102a3c; }
            QHeaderView::section { background: #203f53; color: white; padding: 7px; border: none; }
            QPlainTextEdit { background: #102334; color: #e3f5ef; padding: 12px 6px;
                             border: none; border-radius: 9px; font: 11pt Consolas; }
        """)
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(24, 20, 24, 20)
        duzen.setSpacing(12)
        baslik = QLabel("ParkLang")
        baslik.setObjectName("baslik")
        ust = QHBoxLayout()
        logo = QLabel("P")
        logo.setObjectName("logo")
        ust.addWidget(logo)
        ust.addWidget(baslik)
        ust.addWidget(QLabel(f"  /  Canonical LR(1)   ·   {len(self.parser.durumlar)} durum"))
        ust.addStretch()
        ac = QPushButton("Dosya aç")
        ac.clicked.connect(self.dosya_sec)
        ust.addWidget(ac)
        buton = QPushButton("Analiz et")
        buton.setObjectName("tara")
        buton.clicked.connect(self.analiz)
        ust.addWidget(buton)
        self.calistir = QPushButton("Çalıştır")
        self.calistir.setObjectName("calistir")
        self.calistir.clicked.connect(self.yorumla)
        ust.addWidget(self.calistir)
        duzen.addLayout(ust)

        bolme = QSplitter()
        bolme.setHandleWidth(16)
        self.sekmeler = QTabWidget()
        self.kaynak = Editor()
        self.sekmeler.addTab(self.kaynak, "Kaynak")
        self.icerik = QPlainTextEdit()
        self.icerik.setReadOnly(True)
        self.icerik.setPlainText(metin)
        self.sekmeler.addTab(self.icerik, "Grammar")
        bolme.addWidget(self.sekmeler)
        self.tablo = QTableWidget(0, 4)
        self.tablo.setHorizontalHeaderLabels(["Token türü", "Lexeme", "Satır", "Sütun"])
        self.tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tablo.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tablo.verticalHeader().hide()
        self.tablo.setAlternatingRowColors(True)
        self.tablo.setShowGrid(False)
        for i in (0, 1):
            self.tablo.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        for i in (2, 3):
            self.tablo.setColumnWidth(i, 74)
        self.tablo.cellClicked.connect(self.token_sec)
        self.sonuclar = QTabWidget()
        self.sonuclar.addTab(self.tablo, "Token")
        self.adimlar = QTableWidget(0, 3)
        self.adimlar.setHorizontalHeaderLabels(["Stack", "Lookahead", "ACTION"])
        self.adimlar.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.adimlar.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.adimlar.setAlternatingRowColors(True)
        self.adimlar.setShowGrid(False)
        self.adimlar.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.adimlar.setColumnWidth(1, 125)
        self.adimlar.setColumnWidth(2, 115)
        self.adimlar.cellClicked.connect(self.adim_sec)
        self.sonuclar.addTab(self.adimlar, "LR(1) adımları")
        self.agac = AgacPaneli()
        self.agac.secildi.connect(self.dal_sec)
        self.agac_no = self.sonuclar.addTab(self.agac, "Parse Tree")
        self.sim = Simulasyon()
        self.sim.vurgula.connect(self.olay_vurgula)
        self.sim_no = self.sonuclar.addTab(self.sim, "Simülasyon")
        self.cikti = CiktiPaneli()
        self.cikti.secildi.connect(self.cikti_sec)
        self.cikti_no = self.sonuclar.addTab(self.cikti, "Çıktı")
        for baslik, icerik in [("Item Sets", self.parser.kumeler()),
                               ("ACTION / GOTO", self.parser.tablolar())]:
            alan = QPlainTextEdit()
            alan.setReadOnly(True)
            alan.setPlainText(icerik)
            self.sonuclar.addTab(alan, baslik)
        bolme.addWidget(self.sonuclar)
        bolme.setSizes([440, 742])
        duzen.addWidget(bolme, 1)
        self.kural = QLabel()
        self.kural.setWordWrap(True)
        self.kural.hide()
        duzen.addWidget(self.kural)
        self.sonuclar.currentChanged.connect(self.kural.hide)
        self.sonuclar.currentChanged.connect(self.sekme_degisti)
        self.durum = QLabel()
        self.durum.setWordWrap(True)
        duzen.addWidget(self.durum)
        self.kaynak.textChanged.connect(self.degisti)
        self.yukle(ORNEKLER / "01-otopark.park")

    def dosya_sec(self):
        self.sim.dur()
        yol, _ = QFileDialog.getOpenFileName(
            self, "Kaynak dosyasını seç", str(ORNEKLER), "ParkLang (*.park *.txt);;Tüm dosyalar (*)"
        )
        if yol:
            self.yukle(Path(yol))

    def yukle(self, yol: Path):
        try:
            metin = yol.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as hata:
            QMessageBox.warning(self, "Dosya okunamadı", f"UTF-8 metin dosyası seçin.\n{hata}")
            return
        self.kaynak.setPlainText(metin)
        self.sekmeler.setTabText(0, yol.name)
        self.analiz()

    def degisti(self):
        self.onayli = None
        self.sim.temizle()
        self.sonuclar.setTabEnabled(self.sim_no, False)
        self.calistir.setEnabled(False)
        self.cikti.temizle()
        self.sonuclar.setTabEnabled(self.cikti_no, False)
        self.agac.yukle(None)
        self.sonuclar.setTabEnabled(self.agac_no, False)
        self.iz = []
        self.adimlar.setRowCount(0)
        self.tokenlar = []
        self.tablo.setRowCount(0)
        self.durum.setStyleSheet("color: #435968")
        self.kural.hide()
        self.durum.setText("Metin değişti. Sonuçları yenilemek için Analiz et düğmesine basın.")

    def konum(self, satir, sutun, uzunluk):
        self.sekmeler.setCurrentIndex(0)
        imlec = QTextCursor(self.kaynak.document().findBlockByNumber(satir - 1))
        imlec.setPosition(imlec.position() + sutun - 1)
        if uzunluk:
            imlec.movePosition(QTextCursor.MoveOperation.NextCharacter,
                               QTextCursor.MoveMode.KeepAnchor, uzunluk)
        self.kaynak.setTextCursor(imlec)
        self.kaynak.setFocus()

    def token_sec(self, i, _sutun):
        t = self.tokenlar[i]
        self.konum(t.satir, t.sutun, len(t.lexeme))

    def yorumla(self):
        if self.onayli is None:
            return
        sonuc = calistir(self.onayli)
        self.cikti.goster(sonuc)
        self.sonuclar.setTabEnabled(self.cikti_no, True)
        self.sekmeler.setCurrentIndex(0)
        self.sonuclar.setCurrentIndex(self.sim_no)
        self.sim.hazirla(sonuc.kapasite, sonuc)
        self.kural.hide()

    def olay_vurgula(self, olay):
        if olay is not None and self.sonuclar.currentIndex() == self.sim_no:
            imlec = self.kaynak.textCursor()
            if imlec.hasSelection():
                imlec.clearSelection()
                self.kaynak.setTextCursor(imlec)
            self.kaynak.vurgula(self.tokenlar[olay.ilk], self.tokenlar[olay.son-1])
        else:
            self.kaynak.vurgula()

    def sekme_degisti(self, indis):
        if indis != self.sim_no:
            self.sim.dur()
            self.kaynak.vurgula()
            if indis == self.cikti_no and self.cikti.sonuc is not None:
                satir = self.sim.indis if self.sim.harita.hareket else self.sim.indis - 1
                self.cikti.satir_goster(satir)
        elif self.onayli:
            self.sim.guncelle()

    def cikti_sec(self, satir):
        self.sim.git(satir + 1)
        self.dal_sec(self.cikti.sonuc.kayitlar[satir].olay)

    def dal_sec(self, dugum):
        ilk = self.tokenlar[dugum.ilk]
        self.konum(ilk.satir, ilk.sutun, 0)
        if dugum.son > dugum.ilk:
            son = self.tokenlar[dugum.son - 1]
            blok = self.kaynak.document().findBlockByNumber(son.satir - 1)
            imlec = self.kaynak.textCursor()
            imlec.setPosition(blok.position() + son.sutun - 1 + len(son.lexeme),
                              QTextCursor.MoveMode.KeepAnchor)
            self.kaynak.setTextCursor(imlec)
        if dugum.kural:
            metin = f"Reduce {dugum.kural} · {self.parser.kural(dugum.kural)}"
        elif dugum.token:
            metin = f"{dugum.simge} · {ilk.lexeme} · Satır {ilk.satir}, sütun {ilk.sutun}"
        else:
            metin = "ε · Boş üretim"
        self.kural.setText(metin)
        self.kural.show()

    def adim_sec(self, i, _sutun):
        adim = self.iz[i]
        self.token_sec(adim.konum, 0)
        if adim.islem == "Reduce":
            self.kural.setText(f"Reduce {adim.hedef} · {self.parser.kural(adim.hedef)}")
            self.kural.show()
        else:
            self.kural.hide()

    def analiz(self):
        self.degisti()
        self.sekmeler.setCurrentIndex(0)
        self.sonuclar.setCurrentIndex(0)
        try:
            self.tokenlar = tara(self.kaynak.toPlainText())
        except LexicalError as hata:
            self.durum.setStyleSheet("color: #ac321b; font-weight: bold")
            self.durum.setText(str(hata))
            self.konum(hata.satir, hata.sutun, 1)
            return
        self.tablo.setRowCount(len(self.tokenlar))
        for i, t in enumerate(self.tokenlar):
            for j, alan in enumerate((t.tur, t.lexeme, t.satir, t.sutun)):
                self.tablo.setItem(i, j, QTableWidgetItem(str(alan)))
        self.tablo.scrollToTop()
        try:
            cozum = self.parser.cozumle(self.tokenlar)
        except SyntaxHatasi as hata:
            self.iz = hata.adimlar
            self.durum.setStyleSheet("color: #ac321b; font-weight: bold")
            self.durum.setText(str(hata))
            t = hata.token
            self.konum(t.satir, t.sutun, len(t.lexeme))
            self.sonuclar.setCurrentIndex(1)
        else:
            self.iz = cozum.adimlar
            self.agac.yukle(cozum.kok)
            self.sonuclar.setTabEnabled(self.agac_no, True)
            try:
                self.onayli = denetle(cozum.kok)
            except SemanticError as hata:
                self.durum.setStyleSheet("color: #ac321b; font-weight: bold")
                self.durum.setText(str(hata))
                t = hata.token
                self.konum(t.satir, t.sutun, len(t.lexeme))
                satir = self.tokenlar.index(t)
                self.tablo.selectRow(satir)
                self.tablo.scrollToItem(self.tablo.item(satir, 0))
            else:
                self.calistir.setEnabled(True)
                self.sonuclar.setTabEnabled(self.sim_no, True)
                self.sim.hazirla(self.onayli.kapasite)
                self.sonuclar.setCurrentIndex(self.sim_no)
                self.durum.setStyleSheet("color: #006c65; font-weight: bold")
                self.durum.setText(
                    f"Accept · {len(self.tokenlar)-1} token + EOF · {len(self.iz)} LR(1) adımı"
                    f"    /    Semantic Analysis başarılı · {self.onayli.olay_sayisi} olay"
                    f" · {self.onayli.ret_sayisi} giriş reddi")
        self.adimlar.setRowCount(len(self.iz))
        for i, adim in enumerate(self.iz):
            islem = adim.islem if adim.hedef is None else f"{adim.islem} {adim.hedef}"
            yigin = " ".join(map(str, adim.yigin))
            for j, alan in enumerate((yigin, self.tokenlar[adim.konum].tur, islem)):
                hucre = QTableWidgetItem(alan)
                hucre.setToolTip(alan)
                self.adimlar.setItem(i, j, hucre)
        if self.iz[-1].islem == "Error":
            self.adimlar.selectRow(len(self.iz)-1)
            self.adimlar.scrollToBottom()
        else:
            self.adimlar.scrollToTop()
