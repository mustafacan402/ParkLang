"""Aşama 03. BNF kurallarını bağımsız token dizileriyle denetler. Uygulama kodu değildir."""
from pathlib import Path
from collections import defaultdict
from itertools import product
from hashlib import sha256

klasor = Path(__file__).resolve().parent
dosya = klasor / "ParkLang.bnf"
kurallar = []
for satir in dosya.read_text(encoding="utf-8-sig").splitlines():
    satir = satir.split("#")[0].strip()
    if satir:
        sol, sag = satir.split("::=")
        kurallar.append((sol.strip(), () if sag.strip() == "ε" else tuple(sag.split())))

baslangic = "<Program>"
adlar = {sol for sol, _ in kurallar}
simge = {s for _, sag in kurallar for s in sag}
terminal = set("""
PARKING CAPACITY PRICE PER HOUR WHEN ENTER EXIT IF ELSE FREE OCCUPIED
ASSIGN SLOT REJECT CALCULATE FEE RELEASE ARRIVE DEPART AT IDENTIFIER NUMBER TIME
LBRACE RBRACE SEMICOLON LT LE EQ NE GE GT
""".split())

def kontrol(kosul, mesaj):
    if not kosul:
        raise ValueError(mesaj)

kontrol(len(kurallar) == len(set(kurallar)), "Yinelenen production var.")
kontrol(baslangic in adlar, "Başlangıç simgesi eksik.")
kontrol(simge - adlar == terminal, f"Tanım farkı: {(simge - adlar) ^ terminal}")

def kapanis(tur):
    sonuc = {baslangic} if tur == "erisim" else set()
    while True:
        once = len(sonuc)
        for sol, sag in kurallar:
            if tur == "erisim":
                if sol in sonuc:
                    sonuc.update(set(sag) & adlar)
            elif set(sag) <= sonuc | (terminal if tur == "uretim" else set()):
                sonuc.add(sol)
        if once == len(sonuc):
            return sonuc

for tur in ("erisim", "uretim"):
    eksik = adlar - kapanis(tur)
    kontrol(not eksik, f"{tur} denetimi başarısız: {eksik}")
kontrol(kapanis("bos") == {"<EventList>"}, "Boş dizi üreten simgeler değişti.")

def turetim(dizi):
    # Her (simge, başlangıç) çifti için türetilebilen bitiş konumlarını bul.
    # Yeni bir aralık kalmayana dek BNF kurallarını uygula.
    n = len(dizi)
    aralik = defaultdict(dict)
    for i, t in enumerate(dizi):
        kontrol(t in terminal, f"Testte bilinmeyen token: {t}")
        aralik[t, i][i+1] = ()
    degisti = True
    while degisti:
        degisti = False
        for no, (sol, sag) in enumerate(kurallar, 1):
            for i in range(n+1):
                yollar = {i: (no,)}
                for s in sag:
                    yollar = {k: iz + alt for j, iz in yollar.items()
                              for k, alt in aralik[s, j].items()}
                    if not yollar:
                        break
                for k, iz in yollar.items():
                    if k not in aralik[sol, i]:
                        aralik[sol, i][k] = iz
                        degisti = True
    return aralik[baslangic, 0].get(n)

kap = "PARKING CAPACITY NUMBER SEMICOLON "
fiyat = "PRICE NUMBER PER HOUR SEMICOLON "
ata = "ASSIGN SLOT SEMICOLON"
ret = "REJECT SEMICOLON"
cikis = "WHEN EXIT LBRACE CALCULATE FEE SEMICOLON RELEASE SLOT SEMICOLON RBRACE "
gel = "ARRIVE IDENTIFIER AT TIME SEMICOLON "
git = "DEPART IDENTIFIER AT TIME SEMICOLON "

def kosul(olcu, op, evet=ata, hayir=ret):
    return f"IF {olcu} {op} NUMBER LBRACE {evet} RBRACE ELSE LBRACE {hayir} RBRACE"

def program(karar, olay=""):
    return kap + fiyat + f"WHEN ENTER LBRACE {karar} RBRACE " + cikis + olay

normal = kosul("FREE", "GT")
ornek = program(normal, gel + git)
olumlu = [
    ("Duyurudaki P5 örneği", ornek),
    ("Takip rehberindeki yedi olay", program(normal, gel*3 + git + gel + git*2)),
    ("Olay yok, doğrudan yer ata", program(ata)),
    ("Giriş talebini reddet", program(ret, gel)),
    ("İki dalda da iç içe IF", program(kosul("CAPACITY", "GE", normal, normal), gel)),
    ("Tek giriş", program(normal, gel)),
]
for olcu, op in product(["FREE", "OCCUPIED", "CAPACITY"], "LT LE EQ NE GE GT".split()):
    olumlu.append((olcu + " " + op, program(kosul(olcu, op), gel + gel)))
olumsuz = [
    ("Boş dosya", ""),
    ("Kapasite eksik", ornek.removeprefix(kap)),
    ("Kapasite iki kez", kap + ornek),
    ("Fiyat eksik", ornek.replace(fiyat, "")),
    ("Fiyat kapasiteden önce", ornek.replace(kap + fiyat, fiyat + kap)),
    ("Giriş bloğu eksik", kap + fiyat + cikis),
    ("Çıkış bloğu eksik", ornek.replace(cikis, "")),
    ("Girişte karar yok", program("")),
    ("Aynı dalda iki karar", program(ata + " " + ret)),
    ("ELSE eksik", program(normal.split(" ELSE")[0])),
    ("Kapanış parantezi eksik", ornek.replace("RBRACE ", "", 1)),
    ("Karşılaştırma operatörü eksik", ornek.replace("GT ", "")),
    ("Eşik sayı yerine araç kimliği", ornek.replace("GT NUMBER", "GT IDENTIFIER")),
    ("Çıkışta yanlış işlem sırası", ornek.replace("CALCULATE FEE SEMICOLON RELEASE SLOT", "RELEASE SLOT SEMICOLON CALCULATE FEE")),
    ("Olay bloklardan önce", gel + ornek),
    ("Araç kimliği eksik", ornek.replace("IDENTIFIER ", "", 1)),
    ("AT eksik", ornek.replace("AT ", "", 1)),
    ("Saat yerine sayı", ornek.replace("TIME ", "NUMBER ", 1)),
    ("Son noktalı virgül eksik", ornek.removesuffix("SEMICOLON ")),
    ("Program sonunda fazladan simge", ornek + "RBRACE"),
]

ornekler = olumlu + olumsuz
kontrol(len({tuple(m.split()) for _, m in ornekler}) == len(ornekler), "Yinelenen test var.")
kapsam = set()
for ad, metin in olumlu:
    iz = turetim(metin.split())
    kontrol(iz, f"Türetilemedi: {ad}")
    # En soldaki non-terminal üzerinden türetimi tekrar oynat.
    dizi = [baslangic]
    for no in iz:
        sol, sag = kurallar[no-1]
        i = next(i for i, s in enumerate(dizi) if s in adlar)
        kontrol(dizi[i] == sol, f"Türetim sırası hatalı: {ad}")
        dizi[i:i+1] = sag
    kontrol(dizi == metin.split(), f"Token dizisi farklı: {ad}")
    kapsam.update(iz)
    if metin == ornek:
        print("P5:", *iz)
for ad, metin in olumsuz:
    kontrol(turetim(metin.split()) is None, f"Beklenmeyen kabul: {ad}")
kontrol(len(kapsam) == len(kurallar), "Kullanılmayan production var.")
print(len(adlar), "non-terminal,", len(terminal), "terminal,", len(kapsam), "production")
print(len(olumlu), "kabul,", len(olumsuz), "ret. Tüm sonuçlar beklendiği gibi.")
print("SHA-256:", sha256(dosya.read_bytes()).hexdigest())
