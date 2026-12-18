"""ParkLang Scanner. Konumlar 1'den başlar. Sekme bir karakter sayılır."""
import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Token:
    tur: str
    lexeme: str
    satir: int
    sutun: int


class LexicalError(ValueError):
    def __init__(self, satir: int, sutun: int, neden: str):
        self.satir = satir
        self.sutun = sutun
        super().__init__(f"Lexical Error · Satır {satir}, sütun {sutun} · {neden}")


ANAHTARLAR = frozenset("""
PARKING CAPACITY PRICE PER HOUR WHEN ENTER EXIT IF ELSE FREE OCCUPIED
ASSIGN SLOT REJECT CALCULATE FEE RELEASE ARRIVE DEPART AT
""".split())
SIMGE = {
    "{": "LBRACE", "}": "RBRACE", ";": "SEMICOLON", "<": "LT", "<=": "LE",
    "==": "EQ", "!=": "NE", ">=": "GE", ">": "GT",
}
AD = re.compile(r"[A-Za-z][A-Za-z0-9_]*")

# Sayı ve saat aynı önekle başlayabilir. Her rakam R sınıfındadır.
GECIS = {
    "başla": {"R": "tek"},
    "tek": {"R": "çift"},
    "çift": {"R": "uzun", ":": "ayraç"},
    "uzun": {"R": "uzun"},
    "ayraç": {"R": "dakika"},
    "dakika": {"R": "saat"},
    "saat": {},
}
KABUL = {"tek": "NUMBER", "çift": "NUMBER", "uzun": "NUMBER", "saat": "TIME"}


def _sayi_veya_saat(metin: str, i: int, satir: int, sutun: int) -> tuple[str, int]:
    durum = "başla"
    hata = "Saat HH:MM biçiminde olmalı. Örnek 09:05."
    while i < len(metin) and metin[i] in "0123456789:":
        sinif = ":" if metin[i] == ":" else "R"
        if sinif not in GECIS[durum]:
            raise LexicalError(satir, sutun, hata)
        durum = GECIS[durum][sinif]
        i += 1
    if durum not in KABUL:
        raise LexicalError(satir, sutun, hata)
    return KABUL[durum], i


def tara(kaynak: str) -> list[Token]:
    metin = kaynak.replace("\r\n", "\n").replace("\r", "\n")
    sonuc = []
    i, satir, sutun = 0, 1, 1
    while i < len(metin):
        ch = metin[i]
        if ch == "\n":
            satir, sutun = satir + 1, 1
            i += 1
            continue
        if ch in " \t":
            sutun += 1
            i += 1
            continue
        if eslesme := AD.match(metin, i):
            ad = eslesme.group()
            tur = ad if ad in ANAHTARLAR else "IDENTIFIER"
            son = eslesme.end()
        elif ch in "0123456789":
            tur, son = _sayi_veya_saat(metin, i, satir, sutun)
        elif i + 1 < len(metin) and metin[i:i+2] in SIMGE:
            tur, son = SIMGE[metin[i:i+2]], i + 2
        elif ch in SIMGE:
            tur, son = SIMGE[ch], i + 1
        elif ch in "!=":
            raise LexicalError(satir, sutun, f"Eksik operatör. '{ch}=' bekleniyor.")
        else:
            raise LexicalError(satir, sutun, f"Tanınmayan karakter {ch!r}.")
        sonuc.append(Token(tur, metin[i:son], satir, sutun))
        sutun += son - i
        i = son
    sonuc.append(Token("EOF", "", satir, sutun))
    return sonuc
