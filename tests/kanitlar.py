"""Proje kökünde python -m tests.kanitlar ile test ekini üretir."""
from html import escape
from pathlib import Path
import unittest

from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication

from parklang.agac import AgacPaneli
from parklang.cikti import para
from parklang.parser import LR1, GRAMMAR
from .test_senaryolar import BEKLENEN, Hata, SenaryoTesti, dosya, incele


HEDEF = Path(__file__).resolve().parents[1] / "output" / "testler"


def agac_kaydet(panel, kok, yol):
    panel.yukle(kok)
    panel.tumu()
    sahne = panel.tuval.scene()
    boyut = sahne.sceneRect().size().toSize()
    resim = QImage(boyut, QImage.Format.Format_RGB32)
    resim.fill(QColor("#f7fafb"))
    p = QPainter(resim)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    sahne.render(p)
    p.end()
    if not resim.save(str(yol)):
        raise OSError(yol)


def ozet(olay, ret, dolu, kapasite, gelir):
    return f"{olay} olay · {ret} ret · {dolu}/{kapasite} dolu · {para(gelir)}"


def gunluk(sonuc):
    if not sonuc.kayitlar:
        return "<p>Olay yok. Bütün park yerleri boş.</p>"
    satirlar = []
    for k in sonuc.kayitlar:
        sure = f"{k.sure} dk" if k.sure is not None else "—"
        ucret = para(k.ucret) if k.ucret is not None else "—"
        satirlar.append(f"<tr><td>{k.saat}</td><td>{escape(k.arac)}</td><td>{k.islem}</td>"
                        f"<td>{k.yer or '—'}</td><td>{sure}</td><td>{ucret}</td>"
                        f"<td>{k.dolu}/{sonuc.kapasite}</td><td>{para(k.gelir)}</td></tr>")
    return ("<table><thead><tr><th>Saat</th><th>Araç</th><th>İşlem</th><th>Yer</th>"
            "<th>Süre</th><th>Ücret</th><th>Dolu</th><th>Gelir</th></tr></thead><tbody>"
            + "".join(satirlar) + "</tbody></table>")


def main():
    testler = unittest.defaultTestLoader.loadTestsFromTestCase(SenaryoTesti)
    if not unittest.TextTestRunner().run(testler).wasSuccessful():
        raise SystemExit("Sonuçlar uyuşmadı. Yeni test eki oluşturulmadı.")
    uygulama = QApplication.instance() or QApplication([])
    panel = AgacPaneli()
    parser = LR1(GRAMMAR.read_text(encoding="utf-8-sig"))
    HEDEF.mkdir(parents=True, exist_ok=True)
    satirlar, ayrintilar = [], []
    gecerli = 0
    for no, b in sorted(BEKLENEN.items()):
        yol = dosya(no)
        kok, sonuc = incele(parser, no)
        kod = escape(yol.read_text(encoding="utf-8-sig"))
        if isinstance(b, Hata):
            beklenen = f"{b.tur} · {b.satir}. satır, {b.sutun}. sütun"
            gercek = escape(sonuc)
            ek = "<p>Interpreter çağrılmadı.</p>"
            tur = "Geçersiz"
        else:
            gecerli += 1
            tur = "Geçerli"
            beklenen = ozet(len(b.olaylar), sum(x[1] is None for x in b.olaylar),
                            len(b.park), b.kapasite, b.gelir)
            gercek = ozet(len(sonuc.kayitlar), sum(k.islem == "Ret" for k in sonuc.kayitlar),
                          len(sonuc.park), sonuc.kapasite, sonuc.gelir)
            png = f"{yol.stem}-agac.png"
            agac_kaydet(panel, kok, HEDEF / png)
            ek = gunluk(sonuc) + f'<p><a href="{png}">Parse Tree görüntüsünü aç (PNG)</a></p>'
        satirlar.append(f'<tr><td><a href="#p{no}">{no:02} · {b.konu}</a></td>'
                        f'<td>{beklenen}</td><td>{gercek}</td><td class="ok">Geçti</td></tr>')
        ayrintilar.append(f'<article id="p{no}"><a href="#liste">↑ Test listesi</a>'
                          f'<h2>{no:02} · {b.konu}</h2><p>{tur} program · '
                          f'<a href="../../ornekler/{yol.name}">{yol.name}</a></p>'
                          f'<pre>{kod}</pre><p><b>Beklenen</b> &nbsp; {beklenen}</p>'
                          f'<p><b>Gerçekleşen</b> &nbsp; {gercek}</p>{ek}</article>')
    toplam = len(satirlar)
    html = f"""<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ParkLang | Test sonuçları</title>
<style>
body{{max-width:1120px;margin:auto;padding:4vw;color:#153044;background:#f5f8fa;font:16px/1.5 'Segoe UI',sans-serif}}
h1,h2{{line-height:1.2}} a,.ok,strong{{color:#006c65;font-weight:600}} a:hover{{color:#9b4418}}
article,section{{margin:24px 0;padding:24px;border-radius:12px;background:white;overflow:auto}}
table{{width:100%;border-collapse:collapse;font-size:14px}}th,td{{text-align:left;vertical-align:top;padding:10px}}
th,pre{{background:#153044;color:white}}tr:nth-child(even){{background:#eff5f6}}
pre{{padding:18px;border-radius:6px;overflow:auto;font:14px/1.5 Consolas,monospace}}
@media print{{body{{padding:0}}article{{break-before:page}}tr{{break-inside:avoid}}pre,th{{color:black}}}}
</style><body id="liste"><strong>ParkLang &nbsp; / &nbsp; Compiler Design &nbsp; / &nbsp; P5</strong>
<h1>Kaynak program testleri</h1>
<p><strong>{toplam}/{toplam} test geçti</strong> &nbsp; · &nbsp; {gecerli} geçerli program çalıştırıldı.
{toplam-gecerli} geçersiz program beklenen hatayla durduruldu.</p>
<p>Kaynak kodu, olay günlüğünü ve geçerli örneklerin Parse Tree görüntülerini incelemek için senaryoya tıklayın.
Doluluk ve gelir programın son durumunu gösterir. Ret, giriş kuralının geri çevirdiği araç sayısıdır.</p>
<section><table><thead><tr><th>Senaryo</th><th>Beklenen</th><th>Gerçekleşen</th><th>Sonuç</th></tr></thead>
<tbody>{''.join(satirlar)}</tbody></table></section>{''.join(ayrintilar)}</body></html>"""
    (HEDEF / "Test-Sonuclari.html").write_text(html, encoding="utf-8")
    print(HEDEF)


if __name__ == "__main__":
    main()
