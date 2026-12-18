"""Onaylanmış Parse Tree üzerinde otopark komutlarını çalıştırır."""
from dataclasses import dataclass
from heapq import heappop, heappush

from .parser import Dugum
from .semantic import OnayliProgram, dakika, giris_karari, olaylar


@dataclass(frozen=True, slots=True)
class Kayit:
    olay: Dugum
    saat: str
    arac: str
    islem: str
    yer: int | None
    sure: int | None
    ucret: int | None  # kuruş, yalnızca çıkışta
    dolu: int
    gelir: int


@dataclass(frozen=True, slots=True)
class Sonuc:
    kapasite: int
    kayitlar: tuple[Kayit, ...]
    park: tuple[tuple[int, str], ...]
    gelir: int

    @property
    def bos(self):
        return self.kapasite - len(self.park)


def calistir(program: OnayliProgram) -> Sonuc:
    if not isinstance(program, OnayliProgram):
        raise TypeError("Çalıştırma için Semantic Analysis onayı gerekiyor.")
    _, _, giris, cikis, liste = program.kok.cocuklar
    aktif: dict[str, tuple[int, int]] = {}
    bosalan = []
    yeni_yer = 1
    gelir = 0
    kayitlar = []
    for olay in olaylar(liste):
        arac = olay.cocuklar[1].token.lexeme
        saat = olay.cocuklar[3].token
        zaman = dakika(saat)
        yer = sure = ucret = None
        if olay.simge == "<Arrival>":
            karar = giris_karari(giris.cocuklar[2], program.kapasite, len(aktif))
            if karar.tur == "REJECT":
                islem = "Ret"
            else:
                islem = "Giriş"
                # Boşalan yerlerin hepsi henüz kullanılmamış yerlerden küçüktür.
                if bosalan:
                    yer = heappop(bosalan)
                else:
                    yer = yeni_yer
                    yeni_yer += 1
                aktif[arac] = (yer, zaman)
        else:
            islem = "Çıkış"
            yer, gelis = aktif[arac]
            for komut in cikis.cocuklar:
                if komut.simge == "<CalculateFee>":
                    sure = zaman - gelis
                    # Tam sayılarla, her çıkışta en yakın kuruşa yuvarla.
                    ucret = (program.saatlik_fiyat * 100 * sure + 30) // 60
                    gelir += ucret
                elif komut.simge == "<ReleaseSlot>":
                    del aktif[arac]
                    heappush(bosalan, yer)
        kayitlar.append(Kayit(olay, saat.lexeme, arac, islem, yer, sure, ucret,
                              len(aktif), gelir))
    park = tuple(sorted((yer, arac) for arac, (yer, _) in aktif.items()))
    return Sonuc(program.kapasite, tuple(kayitlar), park, gelir)
