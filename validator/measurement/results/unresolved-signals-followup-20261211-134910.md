# A 23 bizonytalan hibajelzés célzott utóvizsgálata

Az eredeti 81 jelzéses audit változatlan maradt. Az alábbi eredmény új, verziózott bizonyítékkiegészítés, nem új teljes 30-csomagos mérés.

## A bizonytalanság közérthető értelmezése

**A 13 eldöntetlen jelzés 2 csomaghoz tartozik, nem 13 független validátordöntés.**

| Csomag | Mi maradt eldöntetlen? |
|---|---|
| AssetHive | A teszt nem találta a létrehozási műveletet. Az XML-ben nincs explicit létrehozási kötés, de nem igazolt, hogy a keretrendszer más útvonalon sem biztosította a műveletet. |
| AudioWorkshop | A rekordlétrehozási előfeltételben nem bizonyított a helyesen befejezett kitöltés. Nem különíthető el biztosan a tesztautomatizálás hibája és az alkalmazás által kiürített mező. |

Az AudioWorkshop 12 érintett tesztesete ugyanabban a rekordlétrehozási előfeltételben akadt el. **Ez nem 12 külön alkalmazáshiba és nem 12 független döntés:** a közös előfeltétel bizonytalansága több teszteset eredményében ismétlődik.

Ez a jelentés a megjelent hibajelzések utólagos, asszisztensi bizonyítékauditja. **Nem a 30 csomag validálási döntéseinek teljes, független helyességvizsgálata.** A két csomaghoz kötött eldöntetlen jelzésekből nem következik, hogy a többi 28 csomag döntése igazoltan helyes. A csomagszintű működési megbízhatóságot az eredeti riportok státuszai alapján külön kell bemutatni.

## Jelzéselőfordulás-szintű auditadatok

Az alábbi darabszámok tesztesetekhez vagy XML-findingokhoz kapcsolódó jelzéselőfordulásokat számolnak, nem csomagokat vagy független gyökérhibákat. A 76,47% kizárólag a dönthető pozitív jelzéselőfordulások alátámasztottsági aránya; **nem csomagszintű vagy általános validátorpontosság**.

| Besorolás | Eredeti audit | Utóvizsgálat után |
|---|---:|---:|
| Alátámasztott | 42 | **52** |
| Téves jelzés | 16 | **16** |
| Nem dönthető el | 23 | **13** |

**10 korábban bizonytalan jelzés alátámasztottá vált:** Round15: 2, Round21: 2, Round29: 5, Round35: 1. A fennmaradó 13: Round8 egy esete és Round18 tizenkét esete.

- Dönthető pozitív jelzések helyessége: **52/68 = 76,47%**.
- Téves jelzések aránya a dönthető pozitív jelzések között: **16/68 = 23,53%**.
- Döntési lefedettség: **68/81 = 83,95%**.
- Runtime-only: **49/65 = 75,38%**.
- Logikai alsó/felső határ az összes pozitív jelzésre: **64,20–80,25%**, nem konfidenciaintervallum.
- Recall, FPR, TN és FN ebből továbbra sem számolható.

## Mit bizonyít az új vizsgálat?

**Round15:** a 0 és 27 kulcsot a valódi platformvezérlővel futtattuk offline. A 0 törlődik, a 27 megmarad; öt releváns platformfájl byte-azonos az élő példánnyal. A natív új futásban SQL VatRate=0 mellett a visszanyitott ComboBox null. A számított ÁFA és bruttó összeg helyes. T-AC19 listafeltétele nem futott le, a tényleges hiba az előfeltétel visszanyitása.

**Round21/29:** a tiltott PassID/CourseID fejléc valós, pozitív méretű és látható. A natív Visible érték, típusa és a grid hide állapota mentve van. A sortöréses false konstans valódi klienskóddal stringként reprodukálható; az eredeti történeti ág ennél szűkebb bizonyítékként kezelendő. Hét jelzés, de két közös oszlopprobléma.

**Round35:** az eredeti dataset ItemID=1 rekordján CurrentStock null. A naplók bizonyítják, hogy ez a natív első rekord, nem egy későbbi SQL fixture. A dekóder külön megőrzi a null és a 0 értéket. Új élő StockGuard-futás nem indult.

**Round18:** már pontosan látszik, hogy a DurationSecondsInput Mentés előtt üres, miközben a cím és a pozíció helyes. Nem nevezzük ezt sikeres érvényes kitöltésnek. A közvetlen fill utáni, Tab/újraszámítás előtti állapot és az eredeti tesztforrás azonossága hiányzik; nem erőltetünk alkalmazás- vagy teszthiba-besorolást.

**Round8:** az explicit létrehozási út hiánya továbbra is gyanús, de a történeti jogosultság és natív akciókötés nincs függetlenül bizonyítva. Nem futtattuk engedély nélkül.

## A négy engedélyezett célzott futás

| Round | Kiválasztott esetek | Eredmény | Visszaállítás | Riport |
|---|---:|---|---|---|
| 15 | 2 | {'FAIL': 2} | PASS, zár nélkül | [round15-expensenote-20261211-1320.md](<../../reports/reported-signals-followup/round15-expensenote-20261211-1320.md>) |
| 18 | 12 | {'FAIL': 12} | PASS, zár nélkül | [round0018-audioworkshop-20261211-1324.md](<../../reports/reported-signals-followup/round0018-audioworkshop-20261211-1324.md>) |
| 21 | 2 | {'FAIL': 2} | PASS, zár nélkül | [round0021-passlog-20261211-1337.md](<../../reports/reported-signals-followup/round0021-passlog-20261211-1337.md>) |
| 29 | 5 | {'FAIL': 5} | PASS, zár nélkül | [round0029-coursedesk-20261211-1339.md](<../../reports/reported-signals-followup/round0029-coursedesk-20261211-1339.md>) |

Az öt lifecycle-ellenőrzés mindegyik futásban PASS. A nem kiválasztott feltételek BLOCKED, full_acceptance=false; ezeket nem használjuk a legutolsó teljes riportok helyett. A .env és a privát runtime-konfiguráció hash-e változatlan; kizárólag folyamatonkénti környezeti felülírás történt. XML-/SQL-forráscsomag nem módosult.

Az első diagnosztikai Round15-futás saját dátum-JSON kódolási ERROR-ja külön megmaradt. Offline reprodukció után javítottuk az új állapotmentőt, a visszaállítás már az első kísérletben is PASS volt. Ez nem kerül alkalmazáshibaként vagy téves validátorjelzésként a 81 közé.

## Mind a 23 eredeti bizonytalan jelzés

| Round | Eset | Új besorolás | Bizonyíték |
|---|---|---|---|
| 8 | T-AC2.1 | nem dönthető el |  |
| 15 | T-AC14 | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC14.json](<../../run_data/round15-expensenote-20261208-1321/runtime/b256ee34cda0423b80a5185e7271939f/T-AC14.json>) |
| 15 | T-AC19 | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC19.json](<../../run_data/round15-expensenote-20261208-1321/runtime/b256ee34cda0423b80a5185e7271939f/T-AC19.json>) |
| 18 | T-AC7 | nem dönthető el | [T-AC7.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC7.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>) |
| 18 | T-AC13 | nem dönthető el | [T-AC13.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC13.json>), [T-AC13.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC13.json>) |
| 18 | T-AC14 | nem dönthető el | [T-AC14.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC14.json>), [T-AC14.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC14.json>) |
| 18 | T-AC15 | nem dönthető el | [T-AC15.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC15.json>), [T-AC15.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC15.json>) |
| 18 | T-AC17 | nem dönthető el | [T-AC17.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC17.json>), [T-AC17.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC17.json>) |
| 18 | T-AC18 | nem dönthető el | [T-AC18.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC18.json>), [T-AC18.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC18.json>) |
| 18 | T-AC19 | nem dönthető el | [T-AC19.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC19.json>), [T-AC19.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC19.json>) |
| 18 | T-AC27 | nem dönthető el | [T-AC27.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC27.json>), [T-AC27.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC27.json>) |
| 18 | T-AC28 | nem dönthető el | [T-AC28.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC28.json>), [T-AC28.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC28.json>) |
| 18 | T-AC29 | nem dönthető el | [T-AC29.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC29.json>), [T-AC29.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC29.json>) |
| 18 | T-AC30 | nem dönthető el | [T-AC30.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC30.json>), [T-AC30.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC30.json>) |
| 18 | T-AC31 | nem dönthető el | [T-AC31.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC31.json>), [T-AC31.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC31.json>) |
| 21 | T-AC16 | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC16.json](<../../run_data/round0021-passlog-20261209-2311/runtime/aef11b3d87dc43e5bd533d45a4f7c2bc/T-AC16.json>) |
| 21 | X-AC-DELETED | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [X-AC-DELETED.json](<../../run_data/round0021-passlog-20261209-2311/runtime/aef11b3d87dc43e5bd533d45a4f7c2bc/X-AC-DELETED.json>) |
| 29 | T-AC16 | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC16.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC16.json>) |
| 29 | T-AC17 | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC17.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC17.json>) |
| 29 | T-AC18 | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC18.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC18.json>) |
| 29 | T-AC20 | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC20.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC20.json>) |
| 29 | X-AC-DELETED | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [X-AC-DELETED.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/X-AC-DELETED.json>) |
| 35 | T-AC1 | alátámasztott | [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC1.json](<../../run_data/round0035-stockguard-20261210-1237/runtime/28901fe863654a60a2ec19a16897e9f4/T-AC1.json>) |

## Tételes indoklás

### Round8 – T-AC2.1

A csomag kategórianézetében nincs explicit létrehozó vezérlő, és az eredeti képernyőkép sem mutat Új gombot. Ez erős hiánytünet, de a történeti natív nézet-/jogosultság-/akciókötéshez nincs új, független állapotmentés. Round8 újrafuttatása nem része a négy roundra adott engedélynek; ezért nem változtatjuk bizonyított alkalmazáshibává a korábbi bizonytalanságot.

Bizonyíték: [T-AC2.1.png](<../../run_data/round8-assethive-20261202-0130/runtime/faa76f089d9049559cdf106cbb7858e9/T-AC2.1.png>), [business-cases.json](<../../run_data/round8-assethive-20261202-0130/runtime/faa76f089d9049559cdf106cbb7858e9/business-cases.json>), [report.json](<../../run_data/round8-assethive-20261202-0130/runtime/faa76f089d9049559cdf106cbb7858e9/report.json>).

### Round15 – T-AC14

Az eredeti képernyőkép és a változatlan csomag célzott új futása ugyanazt mutatja: a SQL-ben mentett numerikus ÁFA=0 mellett újranyitáskor a natív ComboBox értéke null. A tényleges platformvezérlő offline végrehajtása a 0 kulcsot törli, a 27-et megtartja. Ez visszatöltési/megjelenítési hiba, nem hibás ÁFA-számítás; T-AC19 listafeltételét a sikertelen előfeltétel miatt nem minősítjük hibásnak.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC14.json](<../../run_data/round15-expensenote-20261208-1321/runtime/b256ee34cda0423b80a5185e7271939f/T-AC14.json>), [T-AC14.png](<../../run_data/round15-expensenote-20261208-1321/runtime/b256ee34cda0423b80a5185e7271939f/T-AC14.png>), [T-AC14.json](<../../run_data/round15-expensenote-20261211-1320/runtime/db5aaf123af84619a6ff18dcfe08895c/T-AC14.json>), [report.json](<../../run_data/round15-expensenote-20261211-1320/runtime/db5aaf123af84619a6ff18dcfe08895c/report.json>).

### Round15 – T-AC19

Az eredeti képernyőkép és a változatlan csomag célzott új futása ugyanazt mutatja: a SQL-ben mentett numerikus ÁFA=0 mellett újranyitáskor a natív ComboBox értéke null. A tényleges platformvezérlő offline végrehajtása a 0 kulcsot törli, a 27-et megtartja. Ez visszatöltési/megjelenítési hiba, nem hibás ÁFA-számítás; T-AC19 listafeltételét a sikertelen előfeltétel miatt nem minősítjük hibásnak.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC19.json](<../../run_data/round15-expensenote-20261208-1321/runtime/b256ee34cda0423b80a5185e7271939f/T-AC19.json>), [T-AC19.png](<../../run_data/round15-expensenote-20261208-1321/runtime/b256ee34cda0423b80a5185e7271939f/T-AC19.png>), [T-AC19.json](<../../run_data/round15-expensenote-20261211-1320/runtime/db5aaf123af84619a6ff18dcfe08895c/T-AC19.json>), [report.json](<../../run_data/round15-expensenote-20261211-1320/runtime/db5aaf123af84619a6ff18dcfe08895c/report.json>).

### Round18 – T-AC7

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC7.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC7.json>), [T-AC7.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC7.png>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC13

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC13.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC13.json>), [T-AC13.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC13.png>), [T-AC13.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC13.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC14

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC14.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC14.json>), [T-AC14.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC14.png>), [T-AC14.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC14.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC15

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC15.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC15.json>), [T-AC15.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC15.png>), [T-AC15.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC15.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC17

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC17.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC17.json>), [T-AC17.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC17.png>), [T-AC17.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC17.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC18

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC18.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC18.json>), [T-AC18.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC18.png>), [T-AC18.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC18.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC19

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC19.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC19.json>), [T-AC19.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC19.png>), [T-AC19.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC19.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC27

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC27.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC27.json>), [T-AC27.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC27.png>), [T-AC27.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC27.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC28

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC28.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC28.json>), [T-AC28.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC28.png>), [T-AC28.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC28.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC29

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC29.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC29.json>), [T-AC29.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC29.png>), [T-AC29.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC29.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC30

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC30.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC30.json>), [T-AC30.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC30.png>), [T-AC30.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC30.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round18 – T-AC31

A célzott futás részletesebben rögzíti a kitöltést. T-AC7-ben a cím és a pozíció megmarad, de a DurationSecondsInput már a Mentés előtt üres; a mentés ilyen állapotban valóban nem érvényes. A közvetlen fill és a későbbi Tab/újraszámítás közti azonnali állapot nincs meg, ezért az automatizálás és a mezőt kiürítő alkalmazás felelőssége nem különíthető el bizonyosan. Az eredeti round18 tesztforrás hash-e sem azonos a jelenlegiével. Az előfeltételben elakadt lista/összesítő/módosítási esetek önálló üzleti hibája továbbra sem bizonyított.

Bizonyíték: [T-AC31.json](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC31.json>), [T-AC31.png](<../../run_data/round0018-audioworkshop-20261208-1520/runtime/afaa567d40164818aa2679d886e60542/T-AC31.png>), [T-AC31.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC31.json>), [T-AC7.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/T-AC7.json>), [report.json](<../../run_data/round0018-audioworkshop-20261211-1324/runtime/350db37c8d5a4cbc96612aac27d73ed7/report.json>).

### Round21 – T-AC16

A változatlan csomag célzott futásában a tiltott PassID fejléc ténylegesen megjelenik: látható stílus, pozitív szélesség és magasság. A natív definíció értéktípusa és a rács oszlopállapota is mentve van, nem csak egy DOM-név. Az eredeti oszlopeltérési jelzés ezzel alátámasztott. Az offline platformkód a sortörésekkel körülvett false konstanst stringként kezeli; a történeti pontos végrehajtási ág külön nem rekonstruálható.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC16.json](<../../run_data/round0021-passlog-20261209-2311/runtime/aef11b3d87dc43e5bd533d45a4f7c2bc/T-AC16.json>), [T-AC16.png](<../../run_data/round0021-passlog-20261209-2311/runtime/aef11b3d87dc43e5bd533d45a4f7c2bc/T-AC16.png>), [T-AC16.json](<../../run_data/round0021-passlog-20261211-1337/runtime/628d06d2f57e46d1905ad4e7bc46bd01/T-AC16.json>), [report.json](<../../run_data/round0021-passlog-20261211-1337/runtime/628d06d2f57e46d1905ad4e7bc46bd01/report.json>).

### Round21 – X-AC-DELETED

A változatlan csomag célzott futásában a tiltott PassID fejléc ténylegesen megjelenik: látható stílus, pozitív szélesség és magasság. A natív definíció értéktípusa és a rács oszlopállapota is mentve van, nem csak egy DOM-név. Az eredeti oszlopeltérési jelzés ezzel alátámasztott. Az offline platformkód a sortörésekkel körülvett false konstanst stringként kezeli; a történeti pontos végrehajtási ág külön nem rekonstruálható.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [X-AC-DELETED.json](<../../run_data/round0021-passlog-20261209-2311/runtime/aef11b3d87dc43e5bd533d45a4f7c2bc/X-AC-DELETED.json>), [X-AC-DELETED.png](<../../run_data/round0021-passlog-20261209-2311/runtime/aef11b3d87dc43e5bd533d45a4f7c2bc/X-AC-DELETED.png>), [X-AC-DELETED.json](<../../run_data/round0021-passlog-20261211-1337/runtime/628d06d2f57e46d1905ad4e7bc46bd01/X-AC-DELETED.json>), [report.json](<../../run_data/round0021-passlog-20261211-1337/runtime/628d06d2f57e46d1905ad4e7bc46bd01/report.json>).

### Round29 – T-AC16

A változatlan csomag célzott futásában a tiltott CourseID fejléc ténylegesen megjelenik: látható stílus, pozitív szélesség és magasság. A natív definíció értéktípusa és a rács oszlopállapota is mentve van, nem csak egy DOM-név. Az eredeti oszlopeltérési jelzés ezzel alátámasztott. Az offline platformkód a sortörésekkel körülvett false konstanst stringként kezeli; a történeti pontos végrehajtási ág külön nem rekonstruálható.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC16.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC16.json>), [T-AC16.png](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC16.png>), [T-AC16.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/T-AC16.json>), [report.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/report.json>).

### Round29 – T-AC17

A változatlan csomag célzott futásában a tiltott CourseID fejléc ténylegesen megjelenik: látható stílus, pozitív szélesség és magasság. A natív definíció értéktípusa és a rács oszlopállapota is mentve van, nem csak egy DOM-név. Az eredeti oszlopeltérési jelzés ezzel alátámasztott. Az offline platformkód a sortörésekkel körülvett false konstanst stringként kezeli; a történeti pontos végrehajtási ág külön nem rekonstruálható.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC17.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC17.json>), [T-AC17.png](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC17.png>), [T-AC17.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/T-AC17.json>), [report.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/report.json>).

### Round29 – T-AC18

A változatlan csomag célzott futásában a tiltott CourseID fejléc ténylegesen megjelenik: látható stílus, pozitív szélesség és magasság. A natív definíció értéktípusa és a rács oszlopállapota is mentve van, nem csak egy DOM-név. Az eredeti oszlopeltérési jelzés ezzel alátámasztott. Az offline platformkód a sortörésekkel körülvett false konstanst stringként kezeli; a történeti pontos végrehajtási ág külön nem rekonstruálható.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC18.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC18.json>), [T-AC18.png](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC18.png>), [T-AC18.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/T-AC18.json>), [report.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/report.json>).

### Round29 – T-AC20

A változatlan csomag célzott futásában a tiltott CourseID fejléc ténylegesen megjelenik: látható stílus, pozitív szélesség és magasság. A natív definíció értéktípusa és a rács oszlopállapota is mentve van, nem csak egy DOM-név. Az eredeti oszlopeltérési jelzés ezzel alátámasztott. Az offline platformkód a sortörésekkel körülvett false konstanst stringként kezeli; a történeti pontos végrehajtási ág külön nem rekonstruálható.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC20.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC20.json>), [T-AC20.png](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/T-AC20.png>), [T-AC20.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/T-AC20.json>), [report.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/report.json>).

### Round29 – X-AC-DELETED

A változatlan csomag célzott futásában a tiltott CourseID fejléc ténylegesen megjelenik: látható stílus, pozitív szélesség és magasság. A natív definíció értéktípusa és a rács oszlopállapota is mentve van, nem csak egy DOM-név. Az eredeti oszlopeltérési jelzés ezzel alátámasztott. Az offline platformkód a sortörésekkel körülvett false konstanst stringként kezeli; a történeti pontos végrehajtási ág külön nem rekonstruálható.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [X-AC-DELETED.json](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/X-AC-DELETED.json>), [X-AC-DELETED.png](<../../run_data/round0029-coursedesk-20261210-0228/runtime/5ea84cbd2f384436a44094b65019a482/X-AC-DELETED.png>), [X-AC-DELETED.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/X-AC-DELETED.json>), [report.json](<../../run_data/round0029-coursedesk-20261211-1339/runtime/84ebf58713d548938e99dab3bd595bb5/report.json>).

### Round35 – T-AC1

Az eredeti mentett natív adatválasz ItemID=1 során CurrentStock=null, a várt érték 0. A DataDefinition közvetlenül a tárolt CurrentStock mezőt vetíti ki. A naplók igazolják, hogy ezt az első rekordot natív CreateFormData hozta létre; a későbbi SQL függőségi fixture előtt már létezett. A tényleges dekóder kontrollja megőrzi a 0 és null különbségét. Ehhez nem kellett új StockGuard-telepítés.

Bizonyíték: [unresolved-signals-offline-proof-20261211.json](<unresolved-signals-offline-proof-20261211.json>), [T-AC1.json](<../../run_data/round0035-stockguard-20261210-1237/runtime/28901fe863654a60a2ec19a16897e9f4/T-AC1.json>), [T-AC1.png](<../../run_data/round0035-stockguard-20261210-1237/runtime/28901fe863654a60a2ec19a16897e9f4/T-AC1.png>), [business-journal.json](<../../run_data/round0035-stockguard-20261210-1237/runtime/28901fe863654a60a2ec19a16897e9f4/business-journal.json>), [fixture-recovery.json](<../../run_data/round0035-stockguard-20261210-1237/runtime/28901fe863654a60a2ec19a16897e9f4/fixture-recovery.json>).

## Dokumentálási korlátok

Az asszisztensi utóellenőrzés nem vak humán referencia. A megismételt jelzések korreláltak, a mintakészlet pozitív jelzésekből áll. Az eredeti auditot és a 30-csomagos dolgozatfejezet pillanatképét nem írtuk át; a mostani 52/16/13 eredmény külön verzió.

A gépi fájl minden állítás bizonyítékának SHA-256 lenyomatát és az összes 81 hatályos besorolást tartalmazza. A workspace-en belüli linkek relatívak; külső XML/platformforrás megosztásához külön exportálási jogosultság és csomagolás szükséges.

Eredeti audit: [reported-signals-review-20261211-090910.json](<reported-signals-review-20261211-090910.json>). Gépi utóvizsgálat: [unresolved-signals-followup-20261211-134910.json](<unresolved-signals-followup-20261211-134910.json>).
