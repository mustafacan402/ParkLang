"""Canonical LR(1) tablo üretimi ve Shift/Reduce döngüsü."""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from .scanner import SIMGE, Token

GRAMMAR = Path(__file__).resolve().parents[1] / "grammar" / "ParkLang.bnf"
GORUNUM = {tur: repr(metin) for metin, tur in SIMGE.items()}
GORUNUM.update(EOF="dosya sonu", IDENTIFIER="araç kimliği", TIME="saat", NUMBER="sayı")


@dataclass(frozen=True)
class Adim:
    yigin: tuple[int, ...]
    konum: int
    islem: str
    hedef: int | None = None


@dataclass(frozen=True, slots=True, eq=False)
class Dugum:
    """[ilk, son) aralığı, bu dalın kapsadığı token konumlarını verir."""
    simge: str
    ilk: int
    son: int
    cocuklar: tuple["Dugum", ...] = ()
    kural: int | None = None
    token: Token | None = None

    def gez(self):
        bekleyen = [self]
        while bekleyen:
            dugum = bekleyen.pop()
            yield dugum
            bekleyen.extend(reversed(dugum.cocuklar))


@dataclass
class Cozum:
    adimlar: list[Adim]
    kok: Dugum


class SyntaxHatasi(ValueError):
    def __init__(self, token, beklenen, adimlar):
        self.token = token
        self.beklenen = beklenen
        self.adimlar = adimlar
        bulunan = repr(token.lexeme) if token.tur != "EOF" else "dosya sonu"
        liste = ", ".join(GORUNUM.get(t, t) for t in beklenen)
        super().__init__(f"Syntax Error · Satır {token.satir}, sütun {token.sutun} · "
                         f"Beklenen: {liste}. Bulunan: {bulunan}.")


class LR1:
    def __init__(self, bnf: str):
        self.kurallar = [("<Başlangıç>", ("<Program>",))]
        self.uretimler = defaultdict(list)
        for satir in bnf.splitlines():
            satir = satir.partition("#")[0].strip()
            if not satir:
                continue
            sol, sag = (s.strip() for s in satir.split("::="))
            self.uretimler[sol].append(len(self.kurallar))
            self.kurallar.append((sol, () if sag == "ε" else tuple(sag.split())))
        if "<Program>" not in self.uretimler:
            raise ValueError("Başlangıç kuralı eksik.")
        self.first = {ad: set() for ad in self.uretimler}
        for _, sag in self.kurallar:
            for s in sag:
                if s.startswith("<") and s not in self.first:
                    raise ValueError(f"Tanımsız simge: {s}")
        self._first_hesapla()
        self.action = {}
        self.goto = {}
        self.durumlar = []
        self._tablolar()

    def ilk(self, dizi):
        sonuc = set()
        for s in dizi:
            kume = self.first.get(s, {s})
            sonuc.update(kume - {"ε"})
            if "ε" not in kume:
                return sonuc
        return sonuc | {"ε"}

    def _first_hesapla(self):
        degisti = True
        while degisti:
            degisti = False
            for sol, sag in self.kurallar[1:]:
                yeni = self.ilk(sag) - self.first[sol]
                if yeni:
                    self.first[sol].update(yeni)
                    degisti = True

    def closure(self, baslangic):
        # Her item (production numarası, noktanın yeri, lookahead) üçlüsüdür.
        sonuc = set(baslangic)
        bekleyen = list(sonuc)
        while bekleyen:
            no, nokta, ileri = bekleyen.pop()
            sag = self.kurallar[no][1]
            if nokta == len(sag) or sag[nokta] not in self.uretimler:
                continue
            for b in self.ilk(sag[nokta+1:] + (ileri,)):
                for k in self.uretimler[sag[nokta]]:
                    item = (k, 0, b)
                    if item not in sonuc:
                        sonuc.add(item)
                        bekleyen.append(item)
        return frozenset(sonuc)

    def _eylem(self, i, terminal, yeni):
        eski = self.action.get((i, terminal))
        if eski and eski != yeni:
            tur = "/".join(sorted([eski[0], yeni[0]], reverse=True))
            raise ValueError(f"LR(1) {tur} çakışması: I{i}, {terminal}, {eski} ve {yeni}")
        self.action[i, terminal] = yeni

    def _tablolar(self):
        ilk = self.closure({(0, 0, "EOF")})
        self.durumlar.append(ilk)
        numara = {ilk: 0}
        # Listeye eklenen yeni durumlar da sırayla işlenir.
        for i, durum in enumerate(self.durumlar):
            gecisler = defaultdict(set)
            for no, nokta, ileri in sorted(durum):
                sag = self.kurallar[no][1]
                if nokta < len(sag):
                    gecisler[sag[nokta]].add((no, nokta + 1, ileri))
                elif no == 0:
                    self._eylem(i, "EOF", ("Accept", None))
                else:
                    self._eylem(i, ileri, ("Reduce", no))
            for s in sorted(gecisler):
                # GOTO(I, s). Eşitlik kontrolü lookahead bilgisini de içerir.
                hedef = self.closure(gecisler[s])
                if hedef not in numara:
                    numara[hedef] = len(self.durumlar)
                    self.durumlar.append(hedef)
                if s in self.uretimler:
                    self.goto[i, s] = numara[hedef]
                else:
                    self._eylem(i, s, ("Shift", numara[hedef]))

    def ayristir(self, tokenlar: list[Token]) -> list[Adim]:
        return self.cozumle(tokenlar).adimlar

    def cozumle(self, tokenlar: list[Token]) -> Cozum:
        if not tokenlar or tokenlar[-1].tur != "EOF" or any(t.tur == "EOF" for t in tokenlar[:-1]):
            raise ValueError("Token dizisi tek bir EOF ile bitmeli.")
        yigin = [0]
        dallar = []
        konum = 0
        iz = []
        while True:
            i = yigin[-1]
            token = tokenlar[konum]
            islem, hedef = self.action.get((i, token.tur), ("Error", None))
            iz.append(Adim(tuple(yigin), konum, islem, hedef))
            if islem == "Shift":
                yigin.append(hedef)
                dallar.append(Dugum(token.tur, konum, konum + 1, token=token))
                konum += 1
            elif islem == "Reduce":
                sol, sag = self.kurallar[hedef]
                if sag:
                    del yigin[-len(sag):]
                    cocuklar = tuple(dallar[-len(sag):])
                    del dallar[-len(sag):]
                else:
                    cocuklar = (Dugum("ε", konum, konum),)
                dallar.append(Dugum(sol, cocuklar[0].ilk, konum, cocuklar, hedef))
                yigin.append(self.goto[yigin[-1], sol])
            elif islem == "Accept":
                return Cozum(iz, dallar[0])
            else:
                beklenen = sorted(s for d, s in self.action if d == i)
                raise SyntaxHatasi(token, beklenen, iz)

    def kural(self, no, nokta=None):
        sol, sag = self.kurallar[no]
        parcalar = list(sag)
        if nokta is not None:
            parcalar.insert(nokta, "•")
        return f"{sol} → {' '.join(parcalar) or 'ε'}"

    def kumeler(self):
        satirlar = ["FIRST"]
        for ad, kume in self.first.items():
            satirlar.append(f"{ad} = " + ", ".join(sorted(kume)))
        for i, durum in enumerate(self.durumlar):
            satirlar.append(f"\nI{i}")
            for no, nokta, ileri in sorted(durum):
                satirlar.append(f"  [{self.kural(no, nokta)}, {ileri}]")
        return "\n".join(satirlar)

    def tablolar(self):
        satirlar = ["ACTION / GOTO · Dolu hücreler", "Boş ACTION hücreleri Syntax Error verir."]
        for i in range(len(self.durumlar)):
            satirlar.append(f"\nI{i}")
            for (d, s), (isim, n) in sorted(self.action.items()):
                if d == i:
                    ek = f" {n}" if n is not None else ""
                    satirlar.append(f"  ACTION  {s:22} {isim}{ek}")
            for (d, s), hedef in sorted(self.goto.items()):
                if d == i:
                    satirlar.append(f"  GOTO    {s:22} {hedef}")
        return "\n".join(satirlar)


if __name__ == "__main__":
    parser = LR1(GRAMMAR.read_text(encoding="utf-8-sig"))
    kurallar = "\n".join(f"{i:2}  {parser.kural(i)}" for i in range(len(parser.kurallar)))
    ozet = (f"Canonical LR(1) · {len(parser.durumlar)} durum · "
            f"{len(parser.action)} ACTION · {len(parser.goto)} GOTO · 0 çakışma")
    print(ozet)
    GRAMMAR.with_name("LR1-Tablolar.txt").write_text(
        "\n\n".join([ozet, kurallar, parser.kumeler(), parser.tablolar()]) + "\n",
        encoding="utf-8")
