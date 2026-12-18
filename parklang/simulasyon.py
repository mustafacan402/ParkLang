"""Interpreter günlüğünün ileri ve geri oynatılması."""
from PySide6.QtCore import QElapsedTimer, QTimer, Qt, Signal
from PySide6.QtWidgets import (
    QComboBox, QHBoxLayout, QLabel, QPushButton, QSlider, QVBoxLayout, QWidget,
)

from .cikti import para
from .otopark import Otopark


class Simulasyon(QWidget):
    vurgula = Signal(object)

    def __init__(self):
        super().__init__()
        self.zaman = QElapsedTimer()
        self.saat = QTimer(self)
        self.saat.setInterval(16)
        self.saat.timeout.connect(self.kare)
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(0, 10, 0, 0)
        duzen.setSpacing(9)
        ust = QHBoxLayout()
        self.degerler = []
        for ad in ("SAAT", "DOLULUK", "BOŞ YER", "GELİR"):
            alan = QLabel()
            alan.setStyleSheet("background:white; padding: 8px 10px; border-radius:7px;")
            alan.setProperty("ad", ad)
            self.degerler.append(alan)
            ust.addWidget(alan, 2 if ad == "GELİR" else 1)
        duzen.addLayout(ust)
        self.harita = Otopark()
        duzen.addWidget(self.harita, 1)
        alt = QHBoxLayout()
        self.bilgi = QLabel()
        self.bilgi.setWordWrap(True)
        self.bilgi.setStyleSheet("font-weight:600; color:#164960;")
        alt.addWidget(self.bilgi, 1)
        self.sayfa_geri = QPushButton("‹")
        self.sayfa_ileri = QPushButton("›")
        self.sayfa_geri.setToolTip("Önceki park yerleri")
        self.sayfa_ileri.setToolTip("Sonraki park yerleri")
        self.sayfa = QLabel()
        self.sayfa_geri.clicked.connect(lambda: self.sayfala(-1))
        self.sayfa_ileri.clicked.connect(lambda: self.sayfala(1))
        for alan in (self.sayfa_geri, self.sayfa, self.sayfa_ileri):
            alt.addWidget(alan)
        duzen.addLayout(alt)
        iz = QHBoxLayout()
        self.cubuk = QSlider(Qt.Orientation.Horizontal)
        self.cubuk.valueChanged.connect(self.git)
        self.cubuk.sliderPressed.connect(self.dur)
        self.cubuk.setStyleSheet("""
            QSlider::groove:horizontal { background:#d5e3ea; height:5px; border-radius:2px; }
            QSlider::sub-page:horizontal { background:#008576; border-radius:2px; }
            QSlider::handle:horizontal { background:#006c65; width:14px; margin:-5px 0; border-radius:7px; }
        """)
        self.adim = QLabel()
        iz.addWidget(self.cubuk, 1)
        iz.addWidget(self.adim)
        duzen.addLayout(iz)
        kontrol = QHBoxLayout()
        self.bas = QPushButton("Başa dön")
        self.geri = QPushButton("‹  Geri")
        self.oynat = QPushButton("Oynat")
        self.oynat.setObjectName("tara")
        self.ileri = QPushButton("İleri  ›")
        self.hiz = QComboBox()
        self.hiz.addItems(["0,5×", "1×", "2×", "4×"])
        self.hiz.setCurrentIndex(1)
        self.hiz.setToolTip("Oynatma hızı")
        self.hiz.setStyleSheet("QComboBox { background:white; padding:6px; border:1px solid #bfd1db; border-radius:5px; }")
        self.bas.clicked.connect(lambda: self.git(0))
        self.geri.clicked.connect(lambda: self.git(self.indis-1))
        self.ileri.clicked.connect(lambda: self.git(self.indis+1))
        self.oynat.clicked.connect(self.baslat_durdur)
        for alan in (self.bas, self.geri, self.oynat, self.ileri, self.hiz):
            kontrol.addWidget(alan)
        for buton in self.findChildren(QPushButton):
            buton.setStyleSheet("padding: 7px 10px;")
        duzen.addLayout(kontrol)
        self.temizle()

    def temizle(self):
        self.saat.stop()
        self.kayitlar = ()
        self.hazir = False
        self.indis = 0
        self.sure = 0
        self.harita.park.clear()
        self.harita.sayfa = 0
        self.harita.kapasite = 0
        self.harita.hareket = None
        self.harita.oran = 0
        self.harita.update()
        self.cubuk_araligi(0)
        for etiket in (*self.degerler, self.bilgi, self.adim, self.sayfa):
            etiket.clear()
        for kontrol in (self.bas, self.geri, self.ileri, self.oynat, self.cubuk,
                        self.sayfa_geri, self.sayfa_ileri):
            kontrol.setEnabled(False)
        self.dur()
        self.vurgula.emit(None)

    def cubuk_araligi(self, adet):
        self.cubuk.blockSignals(True)
        self.cubuk.setRange(0, adet)
        self.cubuk.setValue(0)
        self.cubuk.blockSignals(False)

    def hazirla(self, kapasite, sonuc=None):
        self.temizle()
        self.harita.kapasite = kapasite
        if sonuc is not None:
            self.hazir = True
            self.kayitlar = sonuc.kayitlar
            self.cubuk_araligi(len(self.kayitlar))
        self.guncelle()
        if self.kayitlar:
            self.baslat_durdur()

    def sayfala(self, fark):
        self.dur()
        self.harita.hareket = None
        self.sure = 0
        self.harita.sayfa += fark
        self.guncelle()

    def git(self, konum):
        self.dur()
        self.sure = 0
        self.harita.hareket = None
        self.ilerlet(max(0, min(konum, len(self.kayitlar))))

    def ilerlet(self, konum):
        # Geri sararken aynı kaydın tersini uygula. Ret hiçbir yeri değiştirmez.
        while self.indis != konum:
            ileri = self.indis < konum
            k = self.kayitlar[self.indis if ileri else self.indis-1]
            if k.yer is not None:
                if (k.islem == "Giriş") == ileri:
                    self.harita.park[k.yer] = k.arac
                else:
                    del self.harita.park[k.yer]
            self.indis += 1 if ileri else -1
        if self.indis == 0:
            self.harita.sayfa = 0
        elif self.kayitlar[self.indis-1].yer:
            self.harita.sayfa = (self.kayitlar[self.indis-1].yer-1)//self.harita.SAYFA
        self.guncelle()

    def dur(self):
        self.saat.stop()
        self.oynat.setText("Tekrar oynat" if self.indis == len(self.kayitlar) and self.indis else "Oynat")

    def baslat_durdur(self):
        if self.saat.isActive():
            self.dur()
        elif self.kayitlar:
            if self.indis == len(self.kayitlar):
                self.git(0)
            self.zaman.start()
            self.saat.start()
            self.oynat.setText("Duraklat")
            if self.sure >= 0:
                self.hareket_baslat()

    def hareket_baslat(self):
        k = self.kayitlar[self.indis]
        self.harita.hareket = k
        self.hareket_ms = 3600 if k.islem == "Ret" else 1300
        self.harita.oran = self.sure / self.hareket_ms
        if k.yer:
            self.harita.sayfa = (k.yer-1)//self.harita.SAYFA
        self.guncelle()

    def kare(self):
        if not self.saat.isActive():
            return
        self.sure += min(self.zaman.restart(), 100) * (0.5, 1, 2, 4)[self.hiz.currentIndex()]
        if self.sure < 0:
            return
        if self.harita.hareket is None:
            self.hareket_baslat()
        if self.sure < self.hareket_ms:
            self.harita.oran = self.sure / self.hareket_ms
            self.harita.update()
            return
        self.harita.hareket = None
        self.sure = -1100
        self.ilerlet(self.indis + 1)
        if self.indis == len(self.kayitlar):
            self.dur()

    def guncelle(self):
        h = self.harita
        son = self.kayitlar[self.indis-1] if self.indis else None
        k = h.hareket or son
        self.vurgula.emit(k.olay if k else None)
        dolu = len(h.park)
        degerler = (k.saat if k else "– – : – –", f"{dolu}/{h.kapasite}",
                    str(h.kapasite-dolu), para(son.gelir if son else 0))
        for alan, deger in zip(self.degerler, degerler):
            alan.setText(f"<span style='font-size:10px;color:#547080;font-weight:600'>{alan.property('ad')}</span>"
                         f"<br><b style='font-size:18px'>{deger}</b>")
        if not self.hazir:
            metin = "Otopark hazır. Simülasyonu başlatmak için Çalıştır’a basın."
        elif k is None:
            metin = "Başlangıç" if self.kayitlar else "Araç olayı yok. Otopark boş."
        elif k.islem == "Ret":
            metin = f"{k.arac}   ·   Giriş reddedildi. " + ("Otopark dolu." if dolu == h.kapasite else "Giriş kuralı REJECT seçti.")
        elif k.islem == "Giriş":
            metin = f"{k.arac}   ·   {k.yer:02} numaralı yere " + ("giriyor" if h.hareket else "park etti")
        else:
            metin = f"{k.arac}   ·   {k.yer:02} numaralı yerden " + ("çıkıyor" if h.hareket else "çıktı")
            metin += f"   /   {k.sure} dk   /   {para(k.ucret)}"
        self.bilgi.setText(metin)
        self.bilgi.setStyleSheet("font-weight:600; color:" + ("#a1400f" if k and k.islem == "Ret" else "#164960"))
        sayfa_sayisi = (h.kapasite+h.SAYFA-1)//h.SAYFA
        self.sayfa.setText(f"{h.sayfa+1} / {sayfa_sayisi}")
        for alan in (self.sayfa_geri, self.sayfa_ileri, self.sayfa):
            alan.setVisible(sayfa_sayisi > 1)
        self.sayfa_geri.setEnabled(h.sayfa > 0)
        self.sayfa_ileri.setEnabled(h.sayfa+1 < sayfa_sayisi)
        self.cubuk.blockSignals(True)
        self.cubuk.setValue(self.indis)
        self.cubuk.blockSignals(False)
        self.adim.setText(f"{self.indis} / {len(self.kayitlar)} olay" if self.hazir else "Hazır")
        self.geri.setEnabled(self.indis > 0)
        self.bas.setEnabled(bool(self.indis or h.hareket))
        self.ileri.setEnabled(self.indis < len(self.kayitlar))
        self.oynat.setEnabled(bool(self.kayitlar))
        self.cubuk.setEnabled(bool(self.kayitlar))
        if not self.saat.isActive():
            self.dur()
        h.update()
