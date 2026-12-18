# Oriana validációs prototípus

Determinisztikus, négyszintű validációs prototípus generált Oriana
alkalmazáscsomagokhoz (XML- és SQL-artefaktumok). A megadott artefaktumokat
validálja, és a megadott elfogadási teszteket futtatja; nem teljes értékű
MI-alapú alkalmazásgenerátor és nem automatikus tesztgenerátor.

## Validációs szintek

A rendezett lánc leállítja a továbblépést, ha egy korábbi kapu nem engedi a folytatást:

1. **Statikus integritás:** a csomag szerkezete, az artefaktumok azonossága és hivatkozásai.
2. **Séma-megfelelőség:** XML-validálás a megadott Oriana XSD-csomag alapján.
3. **Vállalati validáció:** a külső Oriana Validator, a teljes validációs profilhoz
   illeszkedő DACPAC-cal és sikeres SQL-build bizonyítékkal.
4. **Futásidejű elfogadás:** telepítés kifejezetten jóváhagyott, izolált célra,
   alkalmazásspecifikus böngésző- és SQL-ellenőrzések, tesztadatok takarítása és
   ellenőrzött visszaállítás.

Az eredmények megkülönböztetik a `PASS`, `FAIL`, `ERROR`, `BLOCKED` és `SKIPPED` státuszt.

## Könyvtárak

- [`src/oriana_codegen`](src/oriana_codegen): maga a validációs keretrendszer:
  a négyszintű lánc, a közös eredménymodell és a CLI belépési pont.
- [`tests`](tests): a keretrendszer egység- és integrációs tesztjei. A böngésző- és
  SSH-tesztek kimaradnak, ha a Playwright vagy a Paramiko nincs telepítve.
- [`measurement`](measurement): a 30 értékelt jelölt csomagra vonatkozó csomagszintű
  döntésaudit (`package_reference.py`, `reliability.py`) és a tárolt eredményei a
  [`measurement/results`](measurement/results) könyvtárban.
- [`reports`](reports) és [`run_data`](run_data): a 30 értékelt kör eredeti riportja és
  futási bizonyítéka (vállalati Validator-kimenet, szintenkénti eredmények, futásidejű
  képernyőmentések), körönként a legutolsó eredeti futás, valamint a 29., 34., 35., 37.
  és 38. kör öt későbbi helyreállítási futása. A felülírt korábbi futások és a későbbi
  célzott követő futások nem részei a csomagnak.
- [`runtime`](runtime): példa (titokmentes) konfigurációs fájlok, amelyek a helyi
  futásidejű cél, a smoke teszt, az űrlapok és az elfogadási terv konfigurációjának
  szerkezetét mutatják.
- `deploy_tests`: **ebben a pillanatképben nem szerepel.** A teljes projektben ez a
  könyvtár tartalmazza az alkalmazásspecifikus 4. szintű elfogadási tesztfájlokat:
  generált jelölt csomagonként egy Python-program, amely a közös `oriana_codegen`
  futásidejű elfogadási szerződésre épül (telepítés, böngésző- és SQL-ellenőrzések,
  tesztadatok takarítása és visszaállítás). A validátor maga nem generálja ezeket a
  teszteket; mindegyik felülvizsgált, kifejezett bemenet egy adott csomaghoz.

A `measurement/README.md` a szakdolgozat fejezeteire és ábráira hivatkozik, amelyek nem
részei ennek a pillanatképnek. A `measurement/results` néhány hivatkozása (a 15., 18.,
21. és 29. kör követő futásai, az eredeti tesztadat-csomagok, a `deploy_tests`) a
pillanatképen kívüli fájlokra mutat, ezért nem oldódik fel.

## Helyi telepítés

Python **3.11 vagy újabb** szükséges.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[runtime]" pytest
.\.venv\Scripts\python.exe -m oriana_codegen.cli --help
```

A runtime extra a Paramikót és a Playwrightot telepíti. A böngészős tesztek futtatása
előtt telepítsd a Playwright Chromium binárisát:

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

A teszteket a `.\.venv\Scripts\python.exe -m pytest` paranccsal futtathatod.

Ezeknek a függőségeknek a telepítése nem ad Oriana platformot, vállalati Validator
futtatható fájlt, XSD-csomagot, platform DACPAC-ot vagy privát hozzáférési adatokat.
Ezek külső előfeltételek, nem mellékelt szolgáltatások.

## Csomag validálása

Kezdd a statikus validációval, amely nem csatlakozik alkalmazáshoz és nem telepít:

```powershell
.\.venv\Scripts\python.exe -m oriana_codegen.cli validate C:\path\to\candidate --stage static_integrity
```

A sémavalidáláshoz add meg a megfelelő XSD-csomagot a `--xsd-dir` kapcsolóval vagy az
`ORIANA_XSD_DIR` környezeti változóval. A vállalati validációhoz emellett szükség van a
külső Validatorra és konfigurációjára, a hozzá tartozó DACPAC-könyvtárra és az ellenőrzött
build-manifestre. A futásidejű elfogadáshoz jóváhagyott, izolált célra és
alkalmazásspecifikus tesztfájlra van szükség (a konfiguráció szerkezetét lásd:
`runtime/*.example.json`); ez a tesztfájl olyan artefaktum, amilyet a teljes projekt a
`deploy_tests` könyvtárban tart.

Másold a `.env_example` fájlt `.env` néven, és töltsd ki a környezetednek megfelelő
útvonalakat; a `.env`, a `runtime.local.json` és a `runtime.credentials` fájlt soha ne
commitold.
