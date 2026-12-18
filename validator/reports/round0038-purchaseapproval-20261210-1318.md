# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round0038-purchaseapproval`
- Validated package SHA-256: `da6e433cc8b28b31d80d839aa0c073fa8303b02c0b7eb23ed38b421a206f807f`
- Current package SHA-256: `da6e433cc8b28b31d80d839aa0c073fa8303b02c0b7eb23ed38b421a206f807f`
- Artifacts: 36
- XML files: 32
- SQL files: 4

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 1 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 12 |
| `corporate_validator` | **PASS** | 7 |
| `runtime_acceptance` | **ERROR** | 6 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 12
- Not checkable: **no**
- XML checked / total: 32 / 32
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **ERROR**
- Full acceptance: **no**
- Restoration: **MANUAL_REQUIRED**
- Connection closure: **PASS**
- recovery_required: **yes**
- lock_retained: **yes**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0038-purchaseapproval-20261210-1318\runtime\656227891d764462b9c4eb0a473cf955\report.json`

### Runtime and restoration diagnostics

| Phase | Operation | Exception | Message |
|---|---|---|---|
| deploy | check_remote_folder | FileNotFoundError | Required file or directory was not found. |
| restore | restore | _ProbeFailure | Frozen recovery baselines changed. |
| deploy | deploy | FileNotFoundError | Required file or directory was not found. |
| restore | restore_deployment | _ProbeFailure | Frozen recovery baselines changed. |
- Cases: BLOCKED: 29

| Criterion | Case | Result | Message |
|---|---|---|---|
| T-AC1 | T-AC1 | BLOCKED | Érvényes igény mentése és újranyitása után Subject, Amount, Justification és Currency a bevitt/automatikus értéket adja vissza, Currency = `HUF`. |
| T-AC2 | T-AC2 | BLOCKED | Üres vagy csak szóközt tartalmazó Subject esetén a mentés elutasításra kerül, és nem jön létre igényrekord. |
| T-AC3 | T-AC3 | BLOCKED | Üres Amount esetén a mentés elutasításra kerül. |
| T-AC4 | T-AC4 | BLOCKED | Üres vagy csak szóközt tartalmazó Justification esetén a mentés elutasításra kerül. |
| T-AC5 | T-AC5 | BLOCKED | Amount csak az 1–99999999.99 közötti, legfeljebb két tizedesjegyű értéket fogadja el; külön eset ellenőrizze az 1, 99999999.99, 0, 0.99, 100000000 és 10.005 bemenetet, valamint egy negatív értéket, csendes kerekítés nélkül. |
| T-AC6 | T-AC6 | BLOCKED | A Currency a felületen nem szerkeszthető, és nem HUF érték sem a felületen, sem a mentési úton nem menthető el. |
| T-AC7 | T-AC7 | BLOCKED | Amount = 100000 esetén az igény emberi lépés nélkül `Approved` lesz; vezetői és pénzügyi lépés nem jön létre. |
| T-AC8 | T-AC8 | BLOCKED | Amount = 100000,01 esetén az igény `PendingManager` állapotba kerül; automatikus jóváhagyás nem történik. |
| T-AC9 | T-AC9 | BLOCKED | Amount = 100001 esetén vezetői lépés jön létre, `PendingManager` állapottal, pénzügyi lépés nélkül. |
| T-AC10 | T-AC10 | BLOCKED | Amount = 1000000 esetén vezetői lépés jön létre; a vezetői jóváhagyás után az igény `Approved`, pénzügyi lépés nem jön létre. |
| T-AC11 | T-AC11 | BLOCKED | Amount = 1000000,01 esetén a vezetői jóváhagyás után pénzügyi lépés jön létre és az állapot `PendingFinance`; az igény még nem `Approved`. |
| T-AC12 | T-AC12 | BLOCKED | Amount = 1000001 esetén a vezetői jóváhagyás után `PendingFinance`, a pénzügyi jóváhagyás után `Approved`. |
| T-AC13 | T-AC13 | BLOCKED | Az Amount > 1000000 ágon a pénzügyi lépés csak a vezetői jóváhagyás után létezik; vezetői döntés előtt nincs pénzügyi lépésrekord. |
| T-AC14 | T-AC14 | BLOCKED | Vezetői elutasítás (Comment kitöltve) a 100001 összegű igényt `Rejected` állapotba teszi; további lépés nem jön létre. |
| T-AC15 | T-AC15 | BLOCKED | Vezetői elutasítás az 1000001 összegű igényen `Rejected` állapotot ad, és pénzügyi lépés nem jön létre. |
| T-AC16 | T-AC16 | BLOCKED | Pénzügyi elutasítás (Comment kitöltve) az 1000001 összegű igényt `Rejected` állapotba teszi; a korábbi vezetői jóváhagyás adata változatlan marad. |
| T-AC17 | T-AC17 | BLOCKED | A lezárt (`Approved` vagy `Rejected`) igényhez utólag nem jön létre újabb lépés, és az állapota nem változik. |
| T-AC18 | T-AC18 | BLOCKED | Üres Decision esetén a vezetői és a pénzügyi lépés mentése elutasításra kerül; az igény állapota nem változik. |
| T-AC19 | T-AC19 | BLOCKED | Elutasító Decision üres vagy csak szóközt tartalmazó Comment esetén a lépés mentése elutasításra kerül; jóváhagyásnál üres Comment menthető. |
| T-AC20 | T-AC20 | BLOCKED | Egy igényhez legfeljebb egy vezetői és legfeljebb egy pénzügyi lépés tartozik; két igény lépései nem keverednek. |
| T-AC21 | T-AC21 | BLOCKED | Az elágazási határértékek (100000, 100001, 1000000, 1000001) mindegyike pontosan egy ágra esik, és az ág mind létrehozáskor, mind újranyitás után következetes. |
| T-AC22 | T-AC22 | BLOCKED | Az Igények menüpont a megadott oszlopokkal megnyílik, az Új igény a megfelelő űrlapot nyitja, és a lokalizált Status látszik. |
| T-AC23 | T-AC23 | BLOCKED | A Vezetői jóváhagyás lista pontosan a `PendingManager` fixture igényeket mutatja; `PendingFinance`, `Approved` és `Rejected` igény nem szerepel benne. |
| T-AC24 | T-AC24 | BLOCKED | A Pénzügyi jóváhagyás lista pontosan a `PendingFinance` fixture igényeket mutatja; a vezetői döntés után az igény átkerül a vezetői listából a pénzügyibe. |
| T-AC25 | T-AC25 | BLOCKED | A vezetői vagy pénzügyi döntés mentése után az igény eltűnik a megfelelő jóváhagyási listáról, és az Igények listán az új lokalizált Status látszik. |
| X-AC-LOCALIZATION | X-AC-LOCALIZATION | BLOCKED | Every referenced HU and EN translation exists. |
| X-AC-DECISION-ENUM | X-AC-DECISION-ENUM | BLOCKED | Both native decision pickers offer exactly Approved and Rejected. |
| X-AC-DELETED | X-AC-DELETED | BLOCKED | Server-side request and approval feeds exclude logically deleted owned fixtures. |
| X-AC-WORKFLOW | X-AC-WORKFLOW | BLOCKED | Schema validity and installation are distinct from native live-effective branching. |

## Findings by artifact

### `BusinessObject_OEXP_PurchaseApproval_FinanceApproval.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\BusinessObject_OEXP_PurchaseApproval_FinanceApproval.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `CORPORATE_VALIDATOR_WARNING` | `-` | BusinessObject_OEXP_PurchaseApproval_FinanceApproval:  source BusinessObject '_ManagerApproval' not found! | - |
| `corporate_validator` | `artifact` | `GuidRequiredRule` | `/BusinessObject/Guid` | BusinessObject_OEXP_PurchaseApproval_FinanceApproval: The 'Guid' element is missing! | Add the required identifier using the platform's established GUID convention. |

### `BusinessObject_OEXP_PurchaseApproval_Head.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\BusinessObject_OEXP_PurchaseApproval_Head.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `GuidRequiredRule` | `/BusinessObject/Guid` | BusinessObject_OEXP_PurchaseApproval_Head: The 'Guid' element is missing! | Add the required identifier using the platform's established GUID convention. |

### `BusinessObject_OEXP_PurchaseApproval_ManagerApproval.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\BusinessObject_OEXP_PurchaseApproval_ManagerApproval.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `CORPORATE_VALIDATOR_WARNING` | `-` | BusinessObject_OEXP_PurchaseApproval_ManagerApproval:  source BusinessObject '_Head' not found! | - |
| `corporate_validator` | `artifact` | `GuidRequiredRule` | `/BusinessObject/Guid` | BusinessObject_OEXP_PurchaseApproval_ManagerApproval: The 'Guid' element is missing! | Add the required identifier using the platform's established GUID convention. |

### `Combo_OEXP_PurchaseApprovalDecision.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Combo_OEXP_PurchaseApprovalDecision.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PurchaseApprovalFinanceApprovalEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Component_OEXP_PurchaseApprovalFinanceApprovalEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PurchaseApprovalFinanceApprovalList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Component_OEXP_PurchaseApprovalFinanceApprovalList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PurchaseApprovalManagerApprovalEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Component_OEXP_PurchaseApprovalManagerApprovalEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PurchaseApprovalManagerApprovalList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Component_OEXP_PurchaseApprovalManagerApprovalList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PurchaseApprovalRequestEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Component_OEXP_PurchaseApprovalRequestEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PurchaseApprovalRequestList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Component_OEXP_PurchaseApprovalRequestList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PurchaseApprovalFinanceApprovalEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DataDefinition_OEXP_PurchaseApprovalFinanceApprovalEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PurchaseApprovalFinanceApprovalList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DataDefinition_OEXP_PurchaseApprovalFinanceApprovalList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PurchaseApprovalManagerApprovalEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DataDefinition_OEXP_PurchaseApprovalManagerApprovalEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PurchaseApprovalManagerApprovalList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DataDefinition_OEXP_PurchaseApprovalManagerApprovalList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PurchaseApprovalRequestEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DataDefinition_OEXP_PurchaseApprovalRequestEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PurchaseApprovalRequestList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DataDefinition_OEXP_PurchaseApprovalRequestList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_PurchaseApprovalFinanceApprovalList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DisplayDefinition_OEXP_PurchaseApprovalFinanceApprovalList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_PurchaseApprovalFinanceApprovalEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `DisplayDefinition_OEXP_PurchaseApprovalManagerApprovalList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DisplayDefinition_OEXP_PurchaseApprovalManagerApprovalList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_PurchaseApprovalManagerApprovalEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `DisplayDefinition_OEXP_PurchaseApprovalRequestList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\DisplayDefinition_OEXP_PurchaseApprovalRequestList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_PurchaseApproval_Head' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_PurchaseApprovalFinanceApproval.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Form_OEXP_PurchaseApprovalFinanceApproval.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_PurchaseApproval_FinanceApproval' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_PurchaseApprovalManagerApproval.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Form_OEXP_PurchaseApprovalManagerApproval.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_PurchaseApproval_ManagerApproval' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_PurchaseApprovalRequest.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Form_OEXP_PurchaseApprovalRequest.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_PurchaseApproval_Head' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `MM_OEXP_PurchaseApproval.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\MM_OEXP_PurchaseApproval.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_PurchaseApproval_FinanceApproval.sql`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\OEXP_PurchaseApproval_FinanceApproval.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_PurchaseApproval_Head.sql`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\OEXP_PurchaseApproval_Head.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_PurchaseApproval_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\OEXP_PurchaseApproval_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_SQL_DANGEROUS_OPERATION` | `line 167` | Potentially destructive SQL operation: DELETE without WHERE. | Review the operation and its scope before building or deploying; no SQL was executed. |

### `OEXP_PurchaseApproval_ManagerApproval.sql`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\OEXP_PurchaseApproval_ManagerApproval.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Profile_OEXP_PurchaseApproval.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Profile_OEXP_PurchaseApproval.xml`
- Root: `Profile`
- Namespace: `http://effector.hu/schema/ns/profile`
- Platform folder: `Profile`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_PurchaseApprovalFinanceApprovalEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Screen_OEXP_PurchaseApprovalFinanceApprovalEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PurchaseApprovalFinanceApprovalEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PurchaseApprovalFinanceApprovalList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Screen_OEXP_PurchaseApprovalFinanceApprovalList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PurchaseApprovalFinanceApprovalList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PurchaseApprovalManagerApprovalEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Screen_OEXP_PurchaseApprovalManagerApprovalEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PurchaseApprovalManagerApprovalEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PurchaseApprovalManagerApprovalList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Screen_OEXP_PurchaseApprovalManagerApprovalList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PurchaseApprovalManagerApprovalList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PurchaseApprovalRequestEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Screen_OEXP_PurchaseApprovalRequestEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PurchaseApprovalRequestEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PurchaseApprovalRequestList.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Screen_OEXP_PurchaseApprovalRequestList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PurchaseApprovalRequestList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Workflow_OEXP_PurchaseApproval.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Workflow_OEXP_PurchaseApproval.xml`
- Root: `Workflow`
- Namespace: `http://effector.hu/schema/ns/workflow`
- Platform folder: `Workflow`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `GuidRequiredRule` | `/Workflow/Guid` | Workflow_OEXP_PurchaseApproval: The 'Guid' element is missing! | Add the required identifier using the platform's established GUID convention. |

### `Workflows.xml`

- Path: `C:\Oriana\tesztadatok\round0038-purchaseapproval\Workflows.xml`
- Root: `Workflows`
- Namespace: `http://effector.hu/schema/ns/workflows`
- Platform folder: `Workflows`
- Severity: **NONE**
- Result: **no findings**

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_TEST_EXECUTION`: Generated test failed at deploy (FileNotFoundError); inspect report.json and restoration evidence. Fix: Correct the runtime inputs and rerun the requested runtime command.
- `runtime_acceptance` / `RUNTIME_RESTORE`: Generated test did not verify restoration; inspect its recovery journal before another run. Fix: Correct the runtime inputs and rerun the requested runtime command.
- `runtime_acceptance` / `RUNTIME_DEPLOY_OPERATION`: deploy: check_remote_folder; FileNotFoundError; path=C:/Oriana/2025.11.-2026.06/Effector/Betanulo/XML/Workflows; errno=2. Required file or directory was not found. Fix: Check the identified local or remote path and the deployment configuration.
- `runtime_acceptance` / `RUNTIME_RESTORE_OPERATION`: restore: restore; _ProbeFailure; rule_id=RUNTIME_RECOVERY_INPUT. Frozen recovery baselines changed. Fix: Inspect the identified operation and resource; reconcile the deployment journal before retrying.
- `runtime_acceptance` / `RUNTIME_DEPLOY_OPERATION`: deploy: deploy; FileNotFoundError; errno=2. Required file or directory was not found. Fix: Check the identified local or remote path and the deployment configuration.
- `runtime_acceptance` / `RUNTIME_RESTORE_OPERATION`: restore: restore_deployment; _ProbeFailure; rule_id=RUNTIME_RECOVERY_INPUT. Frozen recovery baselines changed. Fix: Inspect the identified operation and resource; reconcile the deployment journal before retrying.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0038-purchaseapproval-20261210-1318`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0038-purchaseapproval-20261210-1318\runtime`
