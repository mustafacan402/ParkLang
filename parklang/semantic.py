"""Parse Tree üzerinde, gerçek otoparkı değiştirmeden yapılan ön kontrol."""
import operator
from dataclasses import dataclass

from .parser import Dugum
from .scanner import Token


KARSILASTIR = {
    "LT": operator.lt, "LE": operator.le, "EQ": operator.eq,
    "NE": operator.ne, "GE": operator.ge, "GT": operator.gt,
}


class SemanticError(ValueError):
    def __init__(self, token: Token, neden: str):
        self.token = token
        super().__init__(f"Semantic Error · Satır {token.satir}, sütun {token.sutun} · {neden}")


@dataclass(frozen=True, slots=True)
class OnayliProgram:
    kok: Dugum
    kapasite: int
    saatlik_fiyat: int
    olay_sayisi: int
    ret_sayisi: int


def _sayi(token: Token) -> int:
    try:
        return int(token.lexeme)
    except ValueError:
        raise SemanticError(token, "Sayı işlenemeyecek kadar uzun.") from None


def _pozitif(token: Token, ad: str) -> int:
    sayi = _sayi(token)
    if sayi <= 0:
        raise SemanticError(token, f"{ad} sıfırdan büyük olmalı.")
    return sayi


def dakika(saat: Token) -> int:
    saat_no, dakika_no = map(int, saat.lexeme.split(":"))
    if saat_no > 23 or dakika_no > 59:
        raise SemanticError(saat, f"Geçersiz saat {saat.lexeme}. Saat 00:00 ile 23:59 arasında olmalı.")
    return 60 * saat_no + dakika_no


def giris_karari(blok: Dugum, kapasite: int, dolu: int) -> Token:
    """İç içe IF bloklarında yalnızca seçilen dalı takip et."""
    degerler = {"FREE": kapasite - dolu, "OCCUPIED": dolu, "CAPACITY": kapasite}
    while True:
        karar = blok.cocuklar[1]
        komut = karar.cocuklar[0].token
        if komut.tur != "IF":
            return komut
        _, kosul, evet, _, hayir = karar.cocuklar
        olcu, islem, esik = kosul.cocuklar
        deger = degerler[olcu.cocuklar[0].simge]
        karsilastir = KARSILASTIR[islem.cocuklar[0].simge]
        blok = evet if karsilastir(deger, _sayi(esik.token)) else hayir


def olaylar(liste: Dugum):
    """Sol özyinelemeli EventList içindeki olayları kaynak sırasıyla ver."""
    for dugum in liste.gez():
        if dugum.simge == "<Event>":
            yield dugum.cocuklar[0]


def denetle(kok: Dugum) -> OnayliProgram:
    park, fiyat, giris, _, liste = kok.cocuklar
    kapasite = _pozitif(park.cocuklar[2].token, "Kapasite")
    saatlik = _pozitif(fiyat.cocuklar[1].token, "Saatlik ücret")
    blok = giris.cocuklar[2]
    # Yalnızca aktif araçlar tutulur. Bu aşamada yer atanmaz ve para tahsil edilmez.
    iceride: dict[str, Token] = {}
    onceki = None
    son_dakika = -1
    adet = ret = 0
    for olay in olaylar(liste):
        adet += 1
        kimlik = olay.cocuklar[1].token
        arac = kimlik.lexeme
        saat = olay.cocuklar[3].token
        zaman = dakika(saat)
        if zaman < son_dakika:
            raise SemanticError(saat, f"Zaman geriye gidemez. Önceki olay {onceki.lexeme} "
                                      f"(satır {onceki.satir}), bu olay {saat.lexeme}.")
        # Reddedilen bir giriş de zaman sırasına dahildir.
        onceki, son_dakika = saat, zaman
        if olay.simge == "<Departure>":
            if arac not in iceride:
                raise SemanticError(kimlik, f"“{arac}” otoparkta olmadığı için çıkış yapamaz.")
            del iceride[arac]
            continue
        if arac in iceride:
            ilk = iceride[arac]
            raise SemanticError(kimlik, f"“{arac}” zaten otoparkta. "
                                        f"Giriş saati {ilk.lexeme} (satır {ilk.satir}).")
        karar = giris_karari(blok, kapasite, len(iceride))
        if karar.tur == "REJECT":
            ret += 1
            continue
        if len(iceride) >= kapasite:
            raise SemanticError(kimlik, f"Otopark dolu. {karar.satir}. satırdaki ASSIGN SLOT "
                                        f"komutu “{arac}” için boş yer bulamadı.")
        iceride[arac] = saat
    return OnayliProgram(kok, kapasite, saatlik, adet, ret)
