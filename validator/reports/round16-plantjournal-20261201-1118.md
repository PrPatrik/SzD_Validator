# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round16-plantjournal`
- Validated package SHA-256: `0205c39b3afaa2e5f650dcccbc28ecd9b5c83d231f686b6f01d532f4ba2a9968`
- Current package SHA-256: `0205c39b3afaa2e5f650dcccbc28ecd9b5c83d231f686b6f01d532f4ba2a9968`
- Artifacts: 31
- XML files: 28
- SQL files: 3

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 0 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 12 |
| `corporate_validator` | **PASS** | 1 |
| `runtime_acceptance` | **ERROR** | 7 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 12
- Not checkable: **no**
- XML checked / total: 28 / 28
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **ERROR**
- Full acceptance: **no**
- Restoration: **MANUAL_REQUIRED**
- Connection closure: **PASS**
- recovery_required: **yes**
- lock_retained: **yes**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round16-plantjournal-20261201-1118\runtime\2a2edbae654642ecaede4014e1d8492d\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| CreateFormData | 422 | 261201112120.6569 | foreign_key | dbo.OEXP_PlantJournalPlant | PlantID | FK_OEXP_PlantJournalCare_PlantID | resolved | - |
| Login | 422 | 261201111917.5418 | - | - | - | - | pending | - |

### Runtime and restoration diagnostics

| Phase | Operation | Exception | Message |
|---|---|---|---|
| restore | reconcile_business_writes | TimeoutError | Operation timed out; its remote outcome may be uncertain. |
| runtime | open_new_form | TimeoutError | Operation failed; arbitrary exception text is omitted to protect credentials. |
| restore | restore_deployment | TimeoutError | Operation timed out; its remote outcome may be uncertain. |
- Cases: PASS: 4, ERROR: 1, BLOCKED: 24

| Criterion | Case | Result | Message |
|---|---|---|---|
| - | T-AC1 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC2 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC3 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC4 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC5 | ERROR | Execution stopped at open_new_form: TimeoutError |
| - | T-AC6 | BLOCKED | Plant required |
| - | T-AC7 | BLOCKED | Care date required |
| - | T-AC8 | BLOCKED | Activity required |
| - | T-AC9 | BLOCKED | Watering without water stores NULL |
| - | T-AC10 | BLOCKED | Reject zero water |
| - | T-AC11 | BLOCKED | Reject negative water |
| - | T-AC12 | BLOCKED | Reject over-limit water |
| - | T-AC13 | BLOCKED | Minimum water 0.01 |
| - | T-AC14 | BLOCKED | Maximum water 10000.00 |
| - | T-AC15 | BLOCKED | Clearing water stores NULL |
| - | T-AC16 | BLOCKED | Exactly three activity codes |
| - | T-AC17 | BLOCKED | Plant list columns and New/Edit |
| - | T-AC18 | BLOCKED | Care list plant name and New/Edit |
| - | T-AC19 | BLOCKED | Equal-name plants distinguishable by location |
| - | T-AC20 | BLOCKED | Initial overview never unfiltered |
| - | T-AC21 | BLOCKED | A shows all three activities |
| - | T-AC22 | BLOCKED | Switch A to B excludes A |
| - | T-AC23 | BLOCKED | Empty C clears previous detail |
| - | X-AC-PRECISION | BLOCKED | Reject three decimal places without rounding |
| - | X-AC-LOCALIZATION | BLOCKED | Every referenced HU/EN translation exists |
| - | X-AC-RELATIONSHIP | BLOCKED | SQL FK, BO, lookup and native filter aliases agree |
| - | X-AC-DATES | BLOCKED | Past and future care dates accepted without a default |
| - | X-AC-OPTIONAL-NOTES | BLOCKED | Care notes can be empty |
| - | X-AC-DELETED | BLOCKED | Deleted plants/care excluded from lists, overview and plant picker |

## Findings by artifact

### `BusinessObject_OEXP_PlantJournalCare.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\BusinessObject_OEXP_PlantJournalCare.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `BusinessObject_OEXP_PlantJournalPlant.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\BusinessObject_OEXP_PlantJournalPlant.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_PlantJournalActivity.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Combo_OEXP_PlantJournalActivity.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_PlantJournalPlant.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Combo_OEXP_PlantJournalPlant.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PlantJournalCareEdit.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Component_OEXP_PlantJournalCareEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PlantJournalCareList.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Component_OEXP_PlantJournalCareList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PlantJournalOverviewCare.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Component_OEXP_PlantJournalOverviewCare.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PlantJournalOverviewPlant.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Component_OEXP_PlantJournalOverviewPlant.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PlantJournalPlantEdit.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Component_OEXP_PlantJournalPlantEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PlantJournalPlantList.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Component_OEXP_PlantJournalPlantList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PlantJournalCareEdit.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DataDefinition_OEXP_PlantJournalCareEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PlantJournalCareList.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DataDefinition_OEXP_PlantJournalCareList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PlantJournalOverviewCare.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DataDefinition_OEXP_PlantJournalOverviewCare.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PlantJournalOverviewPlant.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DataDefinition_OEXP_PlantJournalOverviewPlant.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PlantJournalPlantEdit.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DataDefinition_OEXP_PlantJournalPlantEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PlantJournalPlantList.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DataDefinition_OEXP_PlantJournalPlantList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_PlantJournalCareList.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DisplayDefinition_OEXP_PlantJournalCareList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_PlantJournalCareEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_PlantJournalCare' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `DisplayDefinition_OEXP_PlantJournalOverviewCare.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DisplayDefinition_OEXP_PlantJournalOverviewCare.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_PlantJournalOverviewPlant.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DisplayDefinition_OEXP_PlantJournalOverviewPlant.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_PlantJournalPlantList.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\DisplayDefinition_OEXP_PlantJournalPlantList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_PlantJournalPlantEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_PlantJournalPlant' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_PlantJournalCare.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Form_OEXP_PlantJournalCare.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_PlantJournalCare' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_PlantJournalPlant.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Form_OEXP_PlantJournalPlant.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_PlantJournalPlant' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `MM_OEXP_PlantJournal.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\MM_OEXP_PlantJournal.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_PlantJournal_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\OEXP_PlantJournal_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_PlantJournalCare.sql`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\OEXP_PlantJournalCare.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_PlantJournalPlant.sql`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\OEXP_PlantJournalPlant.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_PlantJournalCareEdit.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Screen_OEXP_PlantJournalCareEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PlantJournalCareEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PlantJournalCareList.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Screen_OEXP_PlantJournalCareList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PlantJournalCareList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PlantJournalOverview.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Screen_OEXP_PlantJournalOverview.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Splits/Split/Component1` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component1': [facet 'pattern'] The value 'Component_OEXP_PlantJournalOverviewPlant' is not accepted by the pattern '([0-9]+)\|(^Component([A-Za-z0-9_]+)$)'. Source: Screen.xsd, element /Screen/Splits/Split/Component1, pattern '([0-9]+)\|(^Component([A-Za-z0-9_]+)$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Splits/Split/Component2` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component2': [facet 'pattern'] The value 'Component_OEXP_PlantJournalOverviewCare' is not accepted by the pattern '([0-9]+)\|(^Component([A-Za-z0-9_]+)$)'. Source: Screen.xsd, element /Screen/Splits/Split/Component2, pattern '([0-9]+)\|(^Component([A-Za-z0-9_]+)$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PlantJournalPlantEdit.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Screen_OEXP_PlantJournalPlantEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PlantJournalPlantEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PlantJournalPlantList.xml`

- Path: `C:\Oriana\tesztadatok\round16-plantjournal\Screen_OEXP_PlantJournalPlantList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PlantJournalPlantList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_TEST_EXECUTION`: Generated test failed at open_new_form (TimeoutError); inspect report.json and restoration evidence. Fix: Correct the runtime inputs and rerun the requested runtime command.
- `runtime_acceptance` / `RUNTIME_RESTORE`: Generated test did not verify restoration; inspect its recovery journal before another run. Fix: Correct the runtime inputs and rerun the requested runtime command.
- `runtime_acceptance` / `RUNTIME_RESTORE_OPERATION`: restore: reconcile_business_writes; TimeoutError. Operation timed out; its remote outcome may be uncertain. Fix: Inspect the identified operation and resource; reconcile the deployment journal before retrying.
- `runtime_acceptance` / `RUNTIME_EXECUTION_OPERATION`: runtime: open_new_form; TimeoutError. Operation failed; arbitrary exception text is omitted to protect credentials. Fix: Inspect the identified operation and resource; reconcile the deployment journal before retrying.
- `runtime_acceptance` / `RUNTIME_RESTORE_OPERATION`: restore: restore_deployment; TimeoutError. Operation timed out; its remote outcome may be uncertain. Fix: Inspect the identified operation and resource; reconcile the deployment journal before retrying.
- `runtime_acceptance` / `RUNTIME_APPLICATION_ERROR`: CreateFormData; HTTP 422; reference=261201112120.6569; SqlException; foreign_key; table=dbo.OEXP_PlantJournalPlant; column=PlantID; constraint=FK_OEXP_PlantJournalCare_PlantID Fix: Inspect the application operation and identified SQL binding; do not change rollback safety rules.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261201111917.5418 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round16-plantjournal-20261201-1118`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round16-plantjournal-20261201-1118\runtime`
