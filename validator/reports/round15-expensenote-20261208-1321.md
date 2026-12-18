# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round15-expensenote`
- Validated package SHA-256: `e247f9d44b41f88200132a0135043f4dfd2459b12046e296ba6ae7d89464bd51`
- Current package SHA-256: `e247f9d44b41f88200132a0135043f4dfd2459b12046e296ba6ae7d89464bd51`
- Artifacts: 14
- XML files: 12
- SQL files: 2

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 1 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 5 |
| `corporate_validator` | **PASS** | 1 |
| `runtime_acceptance` | **FAIL** | 1 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 5
- Not checkable: **no**
- XML checked / total: 12 / 12
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **FAIL**
- Full acceptance: **no**
- Restoration: **PASS**
- Connection closure: **PASS**
- lock_retained: **no**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round15-expensenote-20261208-1321\runtime\b256ee34cda0423b80a5185e7271939f\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| Login | 422 | 261208132205.2299 | - | - | - | - | pending | - |
- Cases: PASS: 22, FAIL: 2, BLOCKED: 3

| Criterion | Case | Result | Message |
|---|---|---|---|
| - | T-AC1 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC2 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC3 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC4 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC5 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC6 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC7 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC8 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC9 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC10 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC11 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC12 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC13 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC14 | FAIL | Acceptance assertion failed. |
| - | T-AC15 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC16 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC17 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC18 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC19 | FAIL | Acceptance assertion failed. |
| - | T-AC20 | BLOCKED | Native binding or prerequisite fixture is unavailable. |
| - | T-AC21 | BLOCKED | Native binding or prerequisite fixture is unavailable. |
| - | T-AC22 | BLOCKED | Native binding or prerequisite fixture is unavailable. |
| - | X-AC-LOCALIZATION | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-DELETED | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-FORMAT | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-NET-EDIT | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-DATES | PASS | Native UI and required committed SQL evidence verified. |

## Findings by artifact

### `BusinessObject_OEXP_ExpenseNoteEntry.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\BusinessObject_OEXP_ExpenseNoteEntry.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_ExpenseNoteCategory.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\Combo_OEXP_ExpenseNoteCategory.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_ExpenseNoteVatRate.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\Combo_OEXP_ExpenseNoteVatRate.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_ExpenseNoteEdit.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\Component_OEXP_ExpenseNoteEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_ExpenseNoteList.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\Component_OEXP_ExpenseNoteList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_ExpenseNoteEdit.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\DataDefinition_OEXP_ExpenseNoteEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_ExpenseNoteList.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\DataDefinition_OEXP_ExpenseNoteList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_ExpenseNoteList.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\DisplayDefinition_OEXP_ExpenseNoteList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_ExpenseNoteEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_ExpenseNoteEntry' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_ExpenseNoteEntry.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\Form_OEXP_ExpenseNoteEntry.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_ExpenseNoteEntry' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `MM_OEXP_ExpenseNote.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\MM_OEXP_ExpenseNote.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_ExpenseNote_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\OEXP_ExpenseNote_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_SQL_DANGEROUS_OPERATION` | `line 93` | Potentially destructive SQL operation: DELETE without WHERE. | Review the operation and its scope before building or deploying; no SQL was executed. |

### `OEXP_ExpenseNoteEntry.sql`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\OEXP_ExpenseNoteEntry.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_ExpenseNoteEdit.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\Screen_OEXP_ExpenseNoteEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_ExpenseNoteEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_ExpenseNoteList.xml`

- Path: `C:\Oriana\tesztadatok\round15-expensenote\Screen_OEXP_ExpenseNoteList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_ExpenseNoteList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261208132205.2299 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round15-expensenote-20261208-1321`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round15-expensenote-20261208-1321\runtime`
