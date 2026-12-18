# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round0024-trainingcatalog`
- Validated package SHA-256: `9887fb5486352f6c8f8b9db7ced3bea6187b8b71d3a9691aab06a52073d828aa`
- Current package SHA-256: `9887fb5486352f6c8f8b9db7ced3bea6187b8b71d3a9691aab06a52073d828aa`
- Artifacts: 15
- XML files: 13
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
- XML checked / total: 13 / 13
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **FAIL**
- Full acceptance: **no**
- Restoration: **PASS**
- Connection closure: **PASS**
- lock_retained: **no**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0024-trainingcatalog-20261210-0009\runtime\136654751a9e487389859efa21b532d8\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| Login | 422 | 261210001019.6745 | - | - | - | - | pending | - |
- Cases: PASS: 12, FAIL: 1, BLOCKED: 6

| Criterion | Case | Result | Message |
|---|---|---|---|
| T-AC1 | T-AC1 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC2 | T-AC2 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC3 | T-AC3 | FAIL | No visible validation evidence for the rejected input. |
| T-AC4 | T-AC4 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC5 | T-AC5 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC6 | T-AC6 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC7 | T-AC7 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC8 | T-AC8 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC9 | T-AC9 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC10 | T-AC10 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC11 | T-AC11 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC12 | T-AC12 | BLOCKED | Native BoolSearch tri-state cycle is unavailable. |
| T-AC13 | T-AC13 | BLOCKED | Native BoolSearch tri-state cycle is unavailable. |
| T-AC14 | T-AC14 | BLOCKED | Native BoolSearch tri-state cycle is unavailable. |
| T-AC15 | T-AC15 | BLOCKED | Native BoolSearch tri-state cycle is unavailable. |
| T-AC16 | T-AC16 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC17 | T-AC17 | BLOCKED | Native BoolSearch tri-state cycle is unavailable. |
| X-AC-LOCALIZATION | X-AC-LOCALIZATION | PASS | Native UI and required committed SQL evidence verified. |
| X-AC-DELETED | X-AC-DELETED | BLOCKED | Native BoolSearch tri-state cycle is unavailable. |

## Findings by artifact

### `BusinessObject_OEXP_TrainingCatalogCourse.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\BusinessObject_OEXP_TrainingCatalogCourse.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_TrainingCatalogFormat.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\Combo_OEXP_TrainingCatalogFormat.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_TrainingCatalogLevel.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\Combo_OEXP_TrainingCatalogLevel.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_TrainingCatalogCourseEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\Component_OEXP_TrainingCatalogCourseEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_TrainingCatalogCourseList.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\Component_OEXP_TrainingCatalogCourseList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_TrainingCatalogCourseEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\DataDefinition_OEXP_TrainingCatalogCourseEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_TrainingCatalogCourseList.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\DataDefinition_OEXP_TrainingCatalogCourseList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_TrainingCatalogCourseList.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\DisplayDefinition_OEXP_TrainingCatalogCourseList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_TrainingCatalogCourse' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_TrainingCatalogCourseEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_TrainingCatalogCourse.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\Form_OEXP_TrainingCatalogCourse.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_TrainingCatalogCourse' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `MM_OEXP_TrainingCatalog.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\MM_OEXP_TrainingCatalog.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_TrainingCatalog_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\OEXP_TrainingCatalog_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_SQL_DANGEROUS_OPERATION` | `line 93` | Potentially destructive SQL operation: DELETE without WHERE. | Review the operation and its scope before building or deploying; no SQL was executed. |

### `OEXP_TrainingCatalogCourse.sql`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\OEXP_TrainingCatalogCourse.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Profile_OEXP_TrainingCatalog.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\Profile_OEXP_TrainingCatalog.xml`
- Root: `Profile`
- Namespace: `http://effector.hu/schema/ns/profile`
- Platform folder: `Profile`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_TrainingCatalogCourseEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\Screen_OEXP_TrainingCatalogCourseEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_TrainingCatalogCourseEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_TrainingCatalogCourseList.xml`

- Path: `C:\Oriana\tesztadatok\round0024-trainingcatalog\Screen_OEXP_TrainingCatalogCourseList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_TrainingCatalogCourseList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261210001019.6745 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0024-trainingcatalog-20261210-0009`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0024-trainingcatalog-20261210-0009\runtime`
