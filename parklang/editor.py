"""ParkLang kaynak düzenleyicisi."""
import re

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QSyntaxHighlighter, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget

from .scanner import ANAHTARLAR


class Renklendir(QSyntaxHighlighter):
    def highlightBlock(self, metin):
        for m in re.finditer(r"[A-Za-z][A-Za-z_0-9]*|[0-9]+(?::[0-9]+)?|[{};]|[<>=!]+", metin):
            ad = m.group()
            if ad in {"WHEN", "IF", "ELSE"}:
                renk = "#c4adff"
            elif ad in ANAHTARLAR:
                renk = "#61dec9"
            elif ad[0].isdigit():
                renk = "#ffd18b"
            elif ad[0].isalpha():
                renk = "#b3d7ff"
            else:
                renk = "#dae6f1"
            self.setFormat(m.start(), len(ad), QColor(renk))


class Numaralar(QWidget):
    def paintEvent(self, olay):
        editor = self.parentWidget()
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#102334"))
        p.setFont(editor.font())
        p.setPen(QColor("#8099ad"))
        blok = editor.firstVisibleBlock()
        while blok.isValid():
            y = editor.blockBoundingGeometry(blok).translated(editor.contentOffset()).top()
            if y > self.height():
                break
            p.drawText(0, int(y), self.width()-9, editor.fontMetrics().height(),
                       Qt.AlignmentFlag.AlignRight, str(blok.blockNumber()+1))
            blok = blok.next()
        p.end()


class Editor(QPlainTextEdit):
    def __init__(self):
        super().__init__()
        self.numara = Numaralar(self)
        self.renk = Renklendir(self.document())
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.updateRequest.connect(lambda *_: self.numara.update())
        self.blockCountChanged.connect(self.yerles)

    def yerles(self):
        en = 18 + self.fontMetrics().horizontalAdvance("0") * max(2, len(str(self.blockCount())))
        self.setViewportMargins(en, 0, 0, 0)
        alan = self.viewport().geometry()
        self.numara.setGeometry(alan.left()-en, alan.top(), en-4, alan.height())

    def resizeEvent(self, olay):
        super().resizeEvent(olay)
        self.yerles()

    def vurgula(self, ilk=None, son=None):
        if ilk is None:
            self.setExtraSelections([])
            return
        secim = QTextEdit.ExtraSelection()
        doc = self.document()
        secim.cursor = QTextCursor(doc)
        secim.cursor.setPosition(doc.findBlockByNumber(ilk.satir-1).position()+ilk.sutun-1)
        secim.cursor.setPosition(doc.findBlockByNumber(son.satir-1).position()+son.sutun-1+len(son.lexeme),
                                 QTextCursor.MoveMode.KeepAnchor)
        secim.format = QTextCharFormat()
        secim.format.setBackground(QColor("#20555c"))
        self.setExtraSelections([secim])
        if not self.viewport().rect().contains(self.cursorRect(secim.cursor)):
            self.verticalScrollBar().setValue(max(0, ilk.satir-4))
