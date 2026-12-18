# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round17-boardshelf`
- Validated package SHA-256: `ee1ad87c213a755d9ed9b41ed549e1ce1fdc653bd9d61e28a1b6c6e4160f40ff`
- Current package SHA-256: `ee1ad87c213a755d9ed9b41ed549e1ce1fdc653bd9d61e28a1b6c6e4160f40ff`
- Artifacts: 13
- XML files: 11
- SQL files: 2

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 0 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 5 |
| `corporate_validator` | **PASS** | 1 |
| `runtime_acceptance` | **PASS** | 1 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 5
- Not checkable: **no**
- XML checked / total: 11 / 11
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **PASS**
- Full acceptance: **yes**
- Restoration: **PASS**
- Connection closure: **PASS**
- lock_retained: **no**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round17-boardshelf-20261130-2302\runtime\c6048f59a1a540a1b336f1854e5c596a\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| Login | 422 | 261130230328.7393 | - | - | - | - | pending | - |
- Cases: PASS: 29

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
| - | T-AC14 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC15 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC16 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC17 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC18 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC19 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC20 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC21 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC22 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC23 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC24 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC25 | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-SYMMETRIC | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-INTEGER | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-LOCALIZATION | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-DELETED | PASS | Native UI and required committed SQL evidence verified. |

## Findings by artifact

### `BusinessObject_OEXP_BoardShelfGame.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\BusinessObject_OEXP_BoardShelfGame.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_BoardShelfCategory.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\Combo_OEXP_BoardShelfCategory.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_BoardShelfGameEdit.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\Component_OEXP_BoardShelfGameEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_BoardShelfGameList.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\Component_OEXP_BoardShelfGameList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_BoardShelfGameEdit.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\DataDefinition_OEXP_BoardShelfGameEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_BoardShelfGameList.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\DataDefinition_OEXP_BoardShelfGameList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_BoardShelfGameList.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\DisplayDefinition_OEXP_BoardShelfGameList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_BoardShelfGameEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_BoardShelfGame' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_BoardShelfGame.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\Form_OEXP_BoardShelfGame.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_BoardShelfGame' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `MM_OEXP_BoardShelf.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\MM_OEXP_BoardShelf.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_BoardShelf_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\OEXP_BoardShelf_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_BoardShelfGame.sql`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\OEXP_BoardShelfGame.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_BoardShelfGameEdit.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\Screen_OEXP_BoardShelfGameEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_BoardShelfGameEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_BoardShelfGameList.xml`

- Path: `C:\Oriana\tesztadatok\round17-boardshelf\Screen_OEXP_BoardShelfGameList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_BoardShelfGameList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261130230328.7393 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round17-boardshelf-20261130-2302`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round17-boardshelf-20261130-2302\runtime`
