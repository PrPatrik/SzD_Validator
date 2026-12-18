# Csomagszintű döntésaudit

A 30 csomag értékelése egyetlen, hatáskörhöz kötött, bizonyítékalapú
döntésauditot használ. A mérési egység a csomag. A konkrét hibaindokok
ellenőrzése a csomagreferenciákat támasztja alá; a futási státuszok,
esetszámok, időadatok és helyreállítások az elemzés leíró hátterét adják.

Az aktuális szakdolgozati Word-változat 6–9. fejezete tartalmazza a
számítás levezetését és a 30 csomag csoportosított hibaelemzését; a dokumentum
nem része ennek a csomagnak.

## Modulok

- [package_reference.py](package_reference.py): riportazonossághoz kötött
  csomagreferenciák, csomagdöntések és logikai mutatótartományok számítása.
- [reliability.py](reliability.py): az eredeti riportok offline beolvasása,
  a futási háttéradatok és az illesztett helyreállítások összesítése.
  Ez a döntésaudit közös adatfeldolgozója, nem külön pontossági módszer.

Egyik modul sem indít élő validálást, vállalati validátort, SSH-t, böngészőt
vagy adatbázis-műveletet, és nem tölti be az `.env`-et.

## A csomagszintű számítás

A [csomagdöntés-audit](results/package-decision-audit-20261211.json) a 30 eredeti
riport kötése mellett a referenciákat, a szabályhatáskört és a kiegészítő
bizonyítékgyűjtések adatait is megőrzi.

A négy kapu első nem-PASS státusza adja a csomagdöntést; négy PASS esetén
PASS. A 16 FAIL és 2 PASS összesen 18 bináris döntés, 60%-os döntési
lefedettséggel. A 9 ERROR és 3 BLOCKED technikai nemdöntés külön marad.

Tizenhárom elutasítás igazolt TP. Három elutasítás és két elfogadás
referenciája hiányos. Ha az előbbiekből `x` valóban elutasítandó,
az utóbbiakból `y` valóban elfogadható, akkor:

```text
x = 0..3, y = 0..2
TP = 13 + x; FP = 3 - x; TN = y; FN = 2 - y

Accuracy  / pontosság   = (TP + TN) / (TP + FP + TN + FN)
Precision / precizitás  = TP / (TP + FP)
Recall    / érzékenység = TP / (TP + FN)
```

Az összes lehetséges kitöltésből számított logikai tartományok:

| Mutató | Tartomány |
|---|---:|
| Accuracy / pontosság | 72,22–100% |
| Precision / precizitás | 81,25–100% |
| Recall / érzékenység | 86,67–100% |

Ezek a 18 bináris döntésre vonatkozó logikai határok, nem pontbecslések
vagy konfidenciaintervallumok. A PASS és ugyanazon automatizálás újrafuttatása
önmagában nem teljes negatív referencia. A csomagszintű recall egy már
elutasított csomag további, fel nem ismert hibáit nem méri.

Újraszámítás a `validator` könyvtárból, élő kapcsolat nélkül:

```python
import json
from pathlib import Path

from measurement.package_reference import score_package_reference
from measurement.reliability import latest_reports

audit = json.loads(Path("measurement/results/package-decision-audit-20261211.json").read_bytes())
result = score_package_reference(latest_reports(Path("reports")), audit["reference_labels"])
print(result["bounds"])
```

A referenciák csak a hozzájuk tartozó eredeti riport pontos hash-ével
használhatók. Hiányos vagy eltérő riportkészlet esetén a számítás hibával
leáll, nem választ vissza régebbi eredményre.

## A futási háttéradatok előállítása

```powershell
.\.venv\Scripts\python.exe -m measurement.reliability
```

A parancs időbélyeges JSON- és Markdown-összesítést ír a
[results](results) könyvtárba. A riport a réteg- és esetstátuszokat,
a dönthetőséget, a rétegidőket, az eredeti visszaállításokat és a későbbi,
futásazonossággal összerendelt helyreállításokat tartalmazza.

A runtime FAIL nem jelenti minden eset lefutását. A későbbi helyreállítás
nem írja át az eredeti üzleti eredményt vagy az eredeti lezárási arányt.
A jelentett rétegidő nem alkalmazás-válaszidő.

## Bizonyítékok és ábrák

- [Eredeti jelzésaudit](results/reported-signals-review-20261211-090910.json).
- [Célzott bizonyítékkiegészítés](results/unresolved-signals-followup-20261211-134910.json):
  az aktuális besorolás 52 alátámasztott, 16 téves és 13 eldöntetlen
  jelzéselőfordulás. A 13 eldöntetlen jelzés két csomaghoz tartozik.
- Sankey-diagram: a 30 csomag eredeti státuszútjai hét összevont lánccsoportban;
  az ábra a szakdolgozatban szerepel, a forrásfájlok nem részei ennek a csomagnak.

A `results` könyvtár korábbi eredményállományai történeti bizonyítékok.
Megőrzésük nem jelenti a korábbi mérési eljárások további használatát;
az eredeti riportok és a bizonyítékok változatlanul maradnak.
