# Roundok hibaösszesítése – 2026.12.10.

## Hatókör és számlálás

- **30 round**, roundonként kizárólag a legutolsó eredeti validációs riport alapján.
- Lefedettség: **7, 8, 10, 12–38**. Az 1–6., 9. és 11. roundhoz a riportkönyvtárban nincs roundriport.
- A kiválasztás a riportnevek futási dátumát és időpontját használja, nem a fájlok módosítási idejét. Az eredményeket mindenhol összevetettük a hozzájuk tartozó eredeti strukturált validációs és runtime-riporttal.
- A régi, csatolt 12. riport helyett a **2026.12.01. 00:02** futás számít. A dátum nélküli általános round10-riport régebbi; a teljesítménymérés, a külön séma-negatívkontroll és a tesztterv nem új roundvalidáció.
- A későbbi helyreállítási riport **nem helyettesíti** az eredeti hibás üzleti futást.
- **598 teszteset: 247 PASS, 78 FAIL, 6 ERROR, 267 BLOCKED.** A három runtime-SKIPPED roundhoz nincs jelentett teszteset; ezeket nem számoltuk mesterségesen BLOCKED-nek.
- Runtime rounderedmények: **2 PASS, 14 FAIL, 9 ERROR, 2 BLOCKED, 3 SKIPPED**.
- A validátorok külön **48 ERROR findingot és 374 WARNING findingot** jelentettek. Ezek nem adhatók hozzá a 78 FAIL / 6 ERROR esetszámhoz: ugyanazt a problémát több diagnosztikai szabály is jelenti.
- A FAIL megfigyelt eltérés; az ERROR megszakadt futás vagy életciklushiba; a BLOCKED nem igazolt követelmény. Egyikből sem következik automatikusan, hogy az XML hibás.

## Fő hibacsoportok

| Megfigyelt FAIL típusa | Eset | Érintett roundok | Értelmezés |
|---|---:|---|---|
| Látható oszlopok eltérnek a specifikációtól | **42** | 19, 20, 21, 22, 23, 29, 30, 31, 32, 33, 35, 36 | Több helyen rejtendő azonosító jelenik meg. A 42 eset nem 42 független gyökérok; listára épülő más teszteket is elakaszt. |
| Elutasított bevitelhez nincs látható validációs bizonyíték | **14** | 19, 20, 24, 29, 30, 32, 34, 35 | Az elutasító üzenet vagy annak tesztoldali kötése nem igazolt; nem azonos azzal, hogy az érvénytelen adat biztosan elmentődött. |
| Érvényes UI-mentés nem adott pontosan egy aktív rekordazonosítót | **12** | 18 | A mentés elvárt eredménye nem igazolt; a riport önmagában nem ad pontos gyökérokot. |
| SQL-workflow út hibás | **4** | 10 | Négy FAIL kritérium, összesen öt hibás SQL-próba; a natív workflow-integráció nincs bekötve. Nem teljes UI-elfogadás. |
| Tárolt mezőérték eltér az elvárástól | **3** | 35 | CurrentStock: 1 eset; MinStock: 2 eset. |
| Általános acceptance assertion | **2** | 15 | A riport nem részletezi, melyik összehasonlítás bukott. |
| Kötelező UI-művelet hiányzik vagy nem egyértelmű | **1** | 8 | Az új rekord létrehozásának natív művelete nem volt egyértelműen elérhető. |
| **Összesen** | **78** | | |

**Teljes runtime-PASS csak a 17. és 27. roundban van**, összesen 50 PASS esettel. A 25. és 28. roundban nincs FAIL/ERROR eset, de maradt BLOCKED, ezért ezek nem teljesen elfogadottak.

## Roundonkénti áttekintés

A `P/F/E/B` oszlop sorrendje: **PASS / FAIL / ERROR / BLOCKED**. A statikus validáció két külön eredményét együtt jelöljük. A visszaállítás oszlopa az **eredeti futás** állapota.

| Round / csomag | Legutolsó riport | Statikus | Séma | Vállalati | Runtime | P/F/E/B | Visszaállítás |
|---|---|---|---|---|---|---|---|
| 7 / GameStore | [12.01. 00:01](./round7-gamestore-20261201-0001.md) | PASS/PASS | PASS | FAIL | SKIPPED | 0/0/0/0 | – |
| 8 / AssetHive | [12.02. 01:30](./round8-assethive-20261202-0130.md) | PASS/PASS | PASS | PASS | FAIL | 0/1/0/24 | PASS |
| 10 / TimerTracking | [12.01. 12:05](./round10-timertacking-20261201-1205.md) | PASS/PASS | PASS | PASS | FAIL | 3/4/0/9 | PASS |
| 12 / FeedbackDesk | [12.01. 00:02](./round12-feedbackdesk-20261201-0002.md) | PASS/FAIL | SKIPPED | SKIPPED | SKIPPED | 0/0/0/0 | – |
| 13 / RecipeBox | [12.01. 11:13](./round13-recipebox-20261201-1113.md) | PASS/PASS | PASS | PASS | ERROR | 0/0/1/30 | PASS |
| 14 / WorkshopLog | [12.01. 11:32](./round14-workshoplog-20261201-1132.md) | PASS/PASS | PASS | BLOCKED | SKIPPED | 0/0/0/0 | – |
| 15 / ExpenseNote | [12.08. 13:21](./round15-expensenote-20261208-1321.md) | PASS/PASS | PASS | PASS | FAIL | 22/2/0/3 | PASS |
| 16 / PlantJournal | [12.01. 11:18](./round16-plantjournal-20261201-1118.md) | PASS/PASS | PASS | PASS | ERROR | 4/0/1/24 | MANUAL_REQUIRED |
| 17 / BoardShelf | [11.30. 23:02](./round17-boardshelf-20261130-2302.md) | PASS/PASS | PASS | PASS | PASS | 29/0/0/0 | PASS |
| 18 / AudioWorkshop | [12.08. 15:20](./round0018-audioworkshop-20261208-1520.md) | PASS/PASS | PASS | PASS | FAIL | 14/12/0/7 | PASS |
| 19 / ParcelPoint | [12.09. 22:45](./round0019-parcelpoint-20261209-2245.md) | PASS/PASS | PASS | PASS | FAIL | 12/3/0/0 | PASS |
| 20 / ParkingSpot | [12.09. 23:00](./round0020-parkingspot-20261209-2300.md) | PASS/PASS | PASS | PASS | FAIL | 12/3/0/0 | PASS |
| 21 / PassLog | [12.09. 23:11](./round0021-passlog-20261209-2311.md) | PASS/PASS | PASS | PASS | FAIL | 12/2/0/5 | PASS |
| 22 / FuelLog | [12.09. 23:17](./round0022-fuellog-20261209-2317.md) | PASS/PASS | PASS | PASS | FAIL | 18/2/0/0 | PASS |
| 23 / MeterReading | [12.09. 23:31](./round0023-meterreading-20261209-2331.md) | PASS/PASS | PASS | PASS | FAIL | 12/2/0/5 | PASS |
| 24 / TrainingCatalog | [12.10. 00:09](./round0024-trainingcatalog-20261210-0009.md) | PASS/PASS | PASS | PASS | FAIL | 12/1/0/6 | PASS |
| 25 / WarrantyClaim | [12.10. 01:34](./round0025-warrantyclaim-20261210-0134.md) | PASS/PASS | PASS | PASS | BLOCKED | 18/0/0/3 | PASS |
| 26 / RoomPlanner | [12.10. 09:25](./round0026-roomplanner-20261210-0925.md) | PASS/PASS | PASS | PASS | ERROR | 4/0/1/15 | PASS |
| 27 / DonationDrive | [12.10. 01:58](./round0027-donationdrive-20261210-0158.md) | PASS/PASS | PASS | PASS | PASS | 21/0/0/0 | PASS |
| 28 / SupplierBook | [12.10. 02:12](./round0028-supplierbook-20261210-0212.md) | PASS/PASS | PASS | PASS | BLOCKED | 19/0/0/2 | PASS |
| 29 / CourseDesk | [12.10. 02:28](./round0029-coursedesk-20261210-0228.md) | PASS/PASS | PASS | PASS | ERROR | 4/7/0/12 | MANUAL_REQUIRED |
| 30 / OrderPad | [12.10. 09:39](./round0030-orderpad-20261210-0939.md) | PASS/PASS | PASS | PASS | FAIL | 5/9/0/10 | PASS |
| 31 / TimeSheet | [12.10. 10:56](./round0031-timesheet-20261210-1056.md) | PASS/PASS | PASS | PASS | FAIL | 7/7/0/8 | PASS |
| 32 / TripPlanner | [12.10. 11:30](./round0032-tripplanner-20261210-1130.md) | PASS/PASS | PASS | PASS | ERROR | 1/2/1/15 | PASS |
| 33 / ServiceBook | [12.10. 11:58](./round0033-servicebook-20261210-1158.md) | PASS/PASS | PASS | PASS | FAIL | 9/5/0/5 | PASS |
| 34 / LibraryDesk | [12.10. 12:15](./round0034-librarydesk-20261210-1215.md) | PASS/PASS | PASS | PASS | ERROR | 2/3/1/13 | MANUAL_REQUIRED |
| 35 / StockGuard | [12.10. 12:37](./round0035-stockguard-20261210-1237.md) | PASS/PASS | PASS | PASS | ERROR | 1/7/1/11 | MANUAL_REQUIRED |
| 36 / SeatPlan | [12.10. 12:56](./round0036-seatplan-20261210-1256.md) | PASS/PASS | PASS | PASS | FAIL | 6/6/0/9 | PASS |
| 37 / LeaveFlow | [12.10. 13:07](./round0037-leaveflow-20261210-1307.md) | PASS/PASS | PASS | PASS | ERROR | 0/0/0/22 | MANUAL_REQUIRED |
| 38 / PurchaseApproval | [12.10. 13:18](./round0038-purchaseapproval-20261210-1318.md) | PASS/PASS | PASS | PASS | ERROR | 0/0/0/29 | MANUAL_REQUIRED |
| **Összesen** | **30 round** | | | | | **247/78/6/267** | |

## Minden FAIL és ERROR, valamint a blokkolások oka

Az esetazonosítók az eredeti riportokból származnak. Az azonos üzenetű eseteket együtt soroljuk fel. A BLOCKED esetek követelményleírásait nem nevezzük önálló hibának.

### 7 – GameStore

- **Vállalati FAIL:** `CaptionRequiredRule`, két hiba: a Game és Purchase BusinessObject Caption csomópontja üres.
- Runtime SKIPPED; üzleti követelmény nem lett ellenőrizve.

### 8 – AssetHive

- **FAIL:** T-AC2.1 – `Required UI action is absent or ambiguous: new`.
- **24 BLOCKED:** T-AC1.1 és T-AC1.2 elsőindítási seedelése tiszta adatbázist igényel, de újrahasznált kategóriatábla állt rendelkezésre; a további 22 eset előfeltételhiba vagy biztonságos leállás miatt nem igazolt.

### 10 – TimerTracking

- **FAIL:** T-AC8, T-AC10, T-AC12, T-AC13 – hibás SQL-workflow út.
- A [SQL-integrációs bizonyíték](../run_data/round10-timertacking-20261201-1205/runtime/4c410a6281d6464883b705c7eb084b86/sql-integration.json) öt FAIL próbát tartalmaz: submit, approve, reject, mixed-approve, mixed-reject. Mindegyik SQL 51010 hibával: `native workflow integration is not connected. No data was changed.`
- **9 BLOCKED:** T-AC4, T-AC5, T-AC6, T-AC7, T-AC9, ID-AC1 esetén nincs teljes UI-elfogadás; T-AC11, T-AC14, ID-AC2 SQL-ellenőrzése átment, de a megfelelő teljes UI-viselkedés nem igazolt.

### 12 – FeedbackDesk

- **Statikus FAIL:** `STATIC_DELETED_FIELD_LISTED` – a FeedbackDeskEntry BusinessObject Fields listája tartalmazza a rendszerkezelt Deleted mezőt.
- Séma, vállalati és runtime SKIPPED. Ez nem élő futtatási eredmény.

### 13 – RecipeBox

- **ERROR:** T-AC1 – `open_new_form`, TimeoutError; a natív szerkesztőűrlap nem nyílt meg.
- **API/SQL hiba:** CreateFormData HTTP 422, feloldott SqlException; `CK_OEXP_RecipeBoxRecipe_Category`, `dbo.OEXP_RecipeBoxRecipe.Category`.
- **30 BLOCKED:** a megszakadás után nem igazolt követelmények. A visszaállítás PASS.

### 14 – WorkshopLog

- **Vállalati BLOCKED:** `CORPORATE_BUILD_EVIDENCE`; a beállított `__control_missing_build_manifest__.json` nem létezik.
- A legutolsó riport **kontrolljellegű hiányzó buildbizonyíték-inputot** tükröz. Ebből nem következik WorkshopLog XML- vagy üzleti hiba. Runtime SKIPPED.

### 15 – ExpenseNote

- **FAIL:** T-AC14, T-AC19 – `Acceptance assertion failed.` A pontos hibás összehasonlítás nincs a riportban; nem nevezzük át bizonyíték nélkül konkrét számítási vagy szűrési hibává.
- **3 BLOCKED:** T-AC20, T-AC21, T-AC22 – natív kötés vagy előfeltétel-fixture nem elérhető.

### 16 – PlantJournal

- **ERROR:** T-AC5 – `open_new_form`, TimeoutError.
- **API/SQL hiba:** CreateFormData HTTP 422, feloldott SqlException; `FK_OEXP_PlantJournalCare_PlantID`, hivatkozott `dbo.OEXP_PlantJournalPlant.PlantID`.
- **Visszaállítási hiba:** reconcile_business_writes és restore_deployment TimeoutError; eredetileg MANUAL_REQUIRED.
- **24 BLOCKED:** a megszakadt futás miatt. Ehhez a futáshoz az itt felsorolt későbbi helyreállítási bizonyítékok között nincs közvetlen PASS; ebből nem állítjuk, hogy a jelenlegi célrendszer még zárolt.

### 17 – BoardShelf

- **Nincs FAIL/ERROR/BLOCKED:** 29 PASS, teljes runtime-PASS, visszaállítás PASS.

### 18 – AudioWorkshop

- **12 FAIL:** T-AC7, T-AC13, T-AC14, T-AC15, T-AC17, T-AC18, T-AC19, T-AC27, T-AC28, T-AC29, T-AC30, T-AC31 – `Valid UI save did not create exactly one active identity.`
- **7 BLOCKED:** T-AC20–T-AC26 – natív kötés vagy előfeltétel-fixture nem elérhető a wait_for_requests lépésnél.

### 19 – ParcelPoint

- **FAIL:** T-AC2 – elutasított bevitelhez nincs látható validációs bizonyíték.
- **FAIL:** T-AC12, X-AC-DELETED – látható oszlopok eltérnek a specifikációtól. Az utóbbi itt oszlopellenőrzésen bukott, nem bizonyított törlésiszűrés-hiba.

### 20 – ParkingSpot

- **FAIL:** T-AC3 – elutasító validációs bizonyíték hiányzik.
- **FAIL:** T-AC13, X-AC-DELETED – láthatóoszlop-eltérés.

### 21 – PassLog

- **FAIL:** T-AC16, X-AC-DELETED – láthatóoszlop-eltérés.
- **5 BLOCKED:** T-AC3, T-AC8, T-AC11, T-AC12, T-AC13 – lokalizált natív mezőfelirat nem elérhető.

### 22 – FuelLog

- **FAIL:** T-AC16, X-AC-DELETED – láthatóoszlop-eltérés.

### 23 – MeterReading

- **FAIL:** T-AC16, X-AC-DELETED – láthatóoszlop-eltérés.
- **5 BLOCKED:** T-AC6, T-AC7, T-AC10, T-AC11, T-AC12 – lokalizált natív mezőfelirat nem elérhető.

### 24 – TrainingCatalog

- **FAIL:** T-AC3 – elutasító validációs bizonyíték hiányzik.
- **6 BLOCKED:** T-AC12, T-AC13, T-AC14, T-AC15, T-AC17, X-AC-DELETED – a natív BoolSearch háromállapotú ciklusa nem elérhető a teszt számára.

### 25 – WarrantyClaim

- **Nincs FAIL/ERROR eset**, de **3 BLOCKED**.
- T-AC17, T-AC18 – nincs igazolt natív DateRange_ReportedOn kezdő-/záródátum-kötés; a határértékes és kombinált dátumszűrés nem igazolt.
- T-AC19 – az aktuális nyelvű lista tesztelt, de a HU/EN natív munkamenetváltás kötése nincs igazolva.

### 26 – RoomPlanner

- **ERROR:** T-AC5 – `wait_for_list`, TimeoutError; az általános diagnosztika business_acceptance műveletet jelöl.
- **15 BLOCKED:** a megszakadás után nem igazolt követelmények. A visszaállítás PASS.

### 27 – DonationDrive

- **Nincs FAIL/ERROR/BLOCKED:** 21 PASS, teljes runtime-PASS, visszaállítás PASS.

### 28 – SupplierBook

- **Nincs FAIL/ERROR eset**, de **2 BLOCKED:** T-AC3, T-AC17 – lokalizált natív mezőfelirat nem elérhető.

### 29 – CourseDesk

- **FAIL:** T-AC2, T-AC3 – elutasító validációs bizonyíték hiányzik.
- **5 FAIL:** T-AC16, T-AC17, T-AC18, T-AC20, X-AC-DELETED – láthatóoszlop-eltérés; a forrásüzenet részben csonkolt.
- **12 BLOCKED:** master/detail szerepek nem egyértelműek (3), QTB_CourseID natív lookup nincs igazolva (7), lokalizált natív felirat hiányzik (2).
- **Runtime ERROR / helyreállítási hiba:** _RemoteCommandTimeout, reconcile_business_writes / restore_deployment; utolsó igazolt távoli fázis sql_connect, stdout 34 bájt, stderr 0. Ez önmagában nem bizonyít SQL-szerver-gyökérokot.
- Az eredeti MANUAL_REQUIRED után külön, jóváhagyott helyreállítás **PASS**; az üzleti ERROR/FAIL-ek megmaradnak.

### 30 – OrderPad

- **FAIL:** T-AC3, T-AC4 – elutasító validációs bizonyíték hiányzik.
- **FAIL:** T-AC13, T-AC14 – a részletlista nem várt LineID oszlopot mutat.
- **5 FAIL:** T-AC16, T-AC17, T-AC18, T-AC20, X-AC-DELETED – a master lista nem várt OrderID oszlopot mutat.
- **10 BLOCKED:** master/detail szerepek (2), QTB_OrderID natív lookup (6), lokalizált natív felirat (2).

### 31 – TimeSheet

- **7 FAIL:** T-AC13, T-AC14, T-AC15, T-AC16, T-AC18, X-AC-DELETED, X-AC-BUDGET-EDIT – a master listán nem várt ProjectID látszik. Ez nem önmagában bizonyított keretmódosítási vagy törlésiszűrés-hiba.
- **8 BLOCKED:** master/detail szerepek (2), QTB_ProjectID natív lookup (6).

### 32 – TripPlanner

- **FAIL:** T-AC2 – elutasító validációs bizonyíték hiányzik.
- **FAIL:** T-AC13 – a listán nem várt TripID látszik.
- **ERROR:** T-AC3 – wait_for_requests, _RemoteCommandTimeout; utolsó távoli fázis command_start, stdout/stderr 0 bájt.
- **API hibák:** KeepAlive és GetNewObjectCount HTTP 422. A szervernapló-feloldás unrecognized; konkrét SQL-ok nem igazolt.
- **15 BLOCKED:** megszakadás utáni követelmények; visszaállítás PASS.

### 33 – ServiceBook

- **4 FAIL:** T-AC14, T-AC15, T-AC16, T-AC18 – a járműlista oszlopai eltérnek; a forrásüzenet csonkolt.
- **FAIL:** T-AC17 – a szervizlistán nem várt RecordID látszik.
- **5 BLOCKED:** master/detail szerepek (1), QTB_VehicleID natív lookup (4).

### 34 – LibraryDesk

- **FAIL:** T-AC2, T-AC5, T-AC6 – elutasító validációs bizonyíték hiányzik.
- **ERROR:** T-AC9 – open_new_form, TimeoutError.
- **API hiba:** CreateFormData HTTP 422; nincs hivatkozási kód, ezért konkrét szerveroldali SQL-ok nem igazolt.
- **13 BLOCKED:** QTB_BookID natív lookup (3), megszakadás után további 10 követelmény.
- **Visszaállítási hibák:** reconcile_business_writes távoli parancshibája, majd sikertelen fixture-baseline-ellenőrzés; eredetileg MANUAL_REQUIRED. Külön jóváhagyott helyreállítás később **PASS**.

### 35 – StockGuard

- **FAIL:** T-AC1 – tárolt CurrentStock eltér az elvárástól.
- **FAIL:** T-AC3, T-AC6 – tárolt MinStock eltér az elvárástól.
- **FAIL:** T-AC2, T-AC4, T-AC13 – elutasító validációs bizonyíték hiányzik.
- **FAIL:** T-AC16 – nem várt ItemID oszlop látszik.
- **ERROR:** T-AC17 – wait_for_requests, RuntimeError. A konkrét megfigyelői diagnosztika `RUNTIME_FIXTURE_BINDING`: egy natív íráshoz nincs regisztrált BusinessObject-kötés.
- **11 BLOCKED:** QTB_ItemID natív lookup (8), megszakadás utáni követelmények (3).
- **Visszaállítási hiba:** `RUNTIME_SQL_UNCERTAIN`; eredetileg MANUAL_REQUIRED. Külön jóváhagyott helyreállítás később **PASS**.

### 36 – SeatPlan

- **6 FAIL:** T-AC14, T-AC15, T-AC17, T-AC18, T-AC19, T-AC20 – a listán nem várt EventID látszik.
- **9 BLOCKED:** master/detail szerepek (1), QTB_EventID natív lookup (8).

### 37 – LeaveFlow

- **Runtime ERROR, 22 BLOCKED:** a telepítő az XML/Workflows könyvtárat keresi; check_remote_folder / FileNotFoundError. Üzleti teszt nem futott.
- A Workflows közös nyilvántartás és az egyedi Workflow-erőforrás eltérő telepítési kezelést igényel. A hiányzó almappa nem bizonyít hibás workflow-üzleti logikát.
- **Visszaállítási hiba:** az előkészítés közben megszakadt bizonyítékfagyasztás miatt `Frozen recovery baselines changed`; eredetileg MANUAL_REQUIRED.
- Külön ellenőrzött, módosításmentes előtelepítési helyreállítás **PASS**.

### 38 – PurchaseApproval

- **Runtime ERROR, 29 BLOCKED:** ugyanaz az XML/Workflows útvonalhiba; check_remote_folder / FileNotFoundError. Üzleti teszt nem futott.
- **Visszaállítási hiba:** `Frozen recovery baselines changed`; eredetileg MANUAL_REQUIRED.
- Külön ellenőrzött, módosításmentes előtelepítési helyreállítás **PASS**; a közös workflow-nyilvántartás változatlan maradt.

## Diagnosztikai ERROR findingok – teljes szabályszintű összesítés

| Szabály | Finding | Roundok |
|---|---:|---|
| CaptionRequiredRule | 2 | 7 |
| STATIC_DELETED_FIELD_LISTED | 1 | 12 |
| CORPORATE_BUILD_EVIDENCE | 1 | 14 |
| RUNTIME_TEST_EXECUTION | 9 | 13, 16, 26, 29, 32, 34, 35, 37, 38 |
| RUNTIME_EXECUTION_OPERATION | 7 | 13, 16, 26, 32, 34, 35 |
| RUNTIME_APPLICATION_ERROR | 5 | 13, 16, 32, 34 |
| RUNTIME_DEPLOY_OPERATION | 4 | 37, 38 |
| RUNTIME_RESTORE | 6 | 16, 29, 34, 35, 37, 38 |
| RUNTIME_RESTORE_OPERATION | 13 | 16, 29, 34, 35, 37, 38 |
| **Összesen** | **48** | |

A RUNTIME_TEST_EXECUTION és RUNTIME_RESTORE összefoglaló szabályok ugyanazokat a lentebb/fentebb részletezett műveleti hibákat is jelentik. A 37–38. roundban például a folder-preflight és az általános deploy művelet külön finding, de azonos hiányzó útvonalra vezet.

## Figyelmeztetések – nem összekeverendők a hibákkal

| Szabály | Finding | Értelmezés / érintettség |
|---|---:|---|
| SCHEMA_XSD_PATTERN_ANCHORS | 258 | 29 roundban ismert XSD-regex-anker kompatibilitási kivétel. A séma-PASS nem jelent szigorú XSD-konformitást. |
| CORPORATE_VALIDATOR_VERSION_OUTDATED | 28 | Régi vállalati validátor; minden végrehajtott vállalati ellenőrzésnél, a 12. és 14. kivételével. |
| STATIC_SQL_DANGEROUS_OPERATION | 25 | DELETE WHERE nélkül: 12–15., 18–38. round. Statikus veszélyjelzés, nem bizonyítja, hogy kontrollálatlan törlés történt. |
| RUNTIME_LOGIN_SESSION_PROBE | 25 | A 8., 10., 13., 15–36. roundban Login HTTP 422, de a strukturált diagnosztika authentication_probe=resolved. Nem önálló bizonyíték sikertelen bejelentkezésre. |
| CORPORATE_VALIDATOR_WARNING | 20 | Hiányzó source BusinessObject, DefaultValue default attribútum vagy konstans SQL Trigger/Condition; részletek alább. |
| GuidRequiredRule | 15 | Hiányzó Guid a 7., 34., 35., 37., 38. round egyes erőforrásaiban. A riportok WARNING-ként kezelik. |
| RUNTIME_APPLICATION_LOG_LOOKUP | 2 | 32.: KeepAlive/GetNewObjectCount szervernapló-feloldása unrecognized; az API-hiba megmarad. |
| STATIC_REFERENCE | 1 | 25.: külső ComboDateRange referencia nincs a csomagban; célrendszeri elérhetőség nem igazolt. |
| **Összesen** | **374** | |

A 20 vállalati figyelmeztetés felosztása:

- **Source BusinessObject hiányzik: 8** – 7. Game/Purchase; 34. Loan/Return; 35. Movement; 38. ManagerApproval/FinanceApproval, valamint a 7. két source-figyelmeztetése összesen a fenti 7 tétel helyett **7 finding**. A pontos, ellenőrzött felosztást a következő mondat adja: **7 source, 7 default attribútum, 6 konstans SQL condition = 20**.
- **DefaultValue default attribútum hiányzik: 7** – 21., 22., 25., 27., 31., 33., 34. round.
- **Konstans SQL Trigger/Condition: 6** – 7. Game/Purchase; 34. Loan/Return; 35. Movement; a részletes findingok szerinti tényleges darabszámot az eredeti riportok határozzák meg.

## Külön, későbbi helyreállítási bizonyítékok

Ezek azonos eredeti run_id-hoz tartoznak, de **nem új üzleti validációk**:

| Round | Eredeti visszaállítás | Későbbi helyreállítás |
|---|---|---|
| 29 | MANUAL_REQUIRED | [PASS, nincs lock](../run_data/round29-approved-recovery-20261210-091857/recovery-report.json) |
| 34 | MANUAL_REQUIRED | [PASS, nincs lock](../run_data/round34-approved-draft-recovery-20261210-123537/recovery-report.json) |
| 35 | MANUAL_REQUIRED | [PASS, nincs lock](../run_data/round35-approved-state-recovery-20261210-124645/recovery-report.json) |
| 37 | MANUAL_REQUIRED | [PASS, nincs lock](../run_data/round37-approved-predeployment-recovery-20261210-131231/recovery-report.json) |
| 38 | MANUAL_REQUIRED | [PASS, nincs lock](../run_data/round38-approved-predeployment-recovery-20261210-132039/recovery-report.json) |

Az eredeti 16. round MANUAL_REQUIRED státusza történeti riportadat, nem jelen idejű állapotfelmérés. Ebben a munkában nem futtattunk új élő tesztet vagy adatbázis-helyreállítást.

## Javasolt javítási sorrend

1. **Futtatási/telepítési akadályok:** 37–38. közös workflow-nyilvántartás biztonságos kezelése; 13./16. CreateFormData constraint-ütközés; 26./32. timeout; 34. CreateFormData; 35. natív írásmegfigyelő kötése. A timeoutok okát külön bizonyítani kell.
2. **Közös láthatóoszlop-probléma:** 12 round, 42 FAIL. A 30. korábbi vizsgálatában a whitespace-es konstans boolean kiértékelése reprodukálható magyarázatot adott; ezt nem általánosítjuk bizonyíték nélkül az összes round gyökérokára.
3. **Mentési/tároltérték-eltérések és workflow-bekötés:** 18., 35., 10.; a 15. általános assertionöket előbb részletesebben kell diagnosztizálni.
4. **Elutasító üzenetek és natív tesztkötések:** 14 FAIL, valamint a lookup/master-detail/felirat/BoolSearch/DateRange/nyelvváltás miatti BLOCKED esetek.
5. **Elővalidáció:** 7. Caption, 12. Deleted; a 14. kontroll-manifesztinputot nem szabad termékhibának tekinteni.

Ez az összesítés nem módosít csomag-XML-t, SQL-t, tesztet, `.env`-et vagy eredeti riportot.
