# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round0028-supplierbook`
- Validated package SHA-256: `da90f51ce7d0262ff18b2b083b4fbcabcf3e8cb1ae87b2772e5694d614e114f8`
- Current package SHA-256: `da90f51ce7d0262ff18b2b083b4fbcabcf3e8cb1ae87b2772e5694d614e114f8`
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
| `runtime_acceptance` | **BLOCKED** | 1 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 5
- Not checkable: **no**
- XML checked / total: 12 / 12
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **BLOCKED**
- Full acceptance: **no**
- Restoration: **PASS**
- Connection closure: **PASS**
- lock_retained: **no**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0028-supplierbook-20261210-0212\runtime\5d2063a4f84c4431a547b0ea14b9c552\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| Login | 422 | 261210021327.9655 | - | - | - | - | pending | - |
- Cases: PASS: 19, BLOCKED: 2

| Criterion | Case | Result | Message |
|---|---|---|---|
| T-AC1 | T-AC1 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC2 | T-AC2 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC3 | T-AC3 | BLOCKED | Localized native caption is unavailable. |
| T-AC4 | T-AC4 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC5 | T-AC5 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC6 | T-AC6 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC7 | T-AC7 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC8 | T-AC8 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC9 | T-AC9 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC10 | T-AC10 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC11 | T-AC11 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC12 | T-AC12 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC13 | T-AC13 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC14 | T-AC14 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC15 | T-AC15 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC16 | T-AC16 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC17 | T-AC17 | BLOCKED | Localized native caption is unavailable. |
| T-AC18 | T-AC18 | PASS | Native UI and required committed SQL evidence verified. |
| X-AC-LOCALIZATION | X-AC-LOCALIZATION | PASS | Native UI and required committed SQL evidence verified. |
| X-AC-STATUS | X-AC-STATUS | PASS | Native UI and required committed SQL evidence verified. |
| X-AC-EMAIL-EDGES | X-AC-EMAIL-EDGES | PASS | Native UI and required committed SQL evidence verified. |

## Findings by artifact

### `BusinessObject_OEXP_SupplierBookSupplier.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\BusinessObject_OEXP_SupplierBookSupplier.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_SupplierBookStatus.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\Combo_OEXP_SupplierBookStatus.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_SupplierBookSupplierEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\Component_OEXP_SupplierBookSupplierEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_SupplierBookSupplierList.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\Component_OEXP_SupplierBookSupplierList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_SupplierBookSupplierEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\DataDefinition_OEXP_SupplierBookSupplierEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_SupplierBookSupplierList.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\DataDefinition_OEXP_SupplierBookSupplierList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_SupplierBookSupplierList.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\DisplayDefinition_OEXP_SupplierBookSupplierList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_SupplierBookSupplier' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_SupplierBookSupplierEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_SupplierBookSupplier.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\Form_OEXP_SupplierBookSupplier.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_SupplierBookSupplier' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `MM_OEXP_SupplierBook.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\MM_OEXP_SupplierBook.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_SupplierBook_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\OEXP_SupplierBook_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_SQL_DANGEROUS_OPERATION` | `line 87` | Potentially destructive SQL operation: DELETE without WHERE. | Review the operation and its scope before building or deploying; no SQL was executed. |

### `OEXP_SupplierBookSupplier.sql`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\OEXP_SupplierBookSupplier.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Profile_OEXP_SupplierBook.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\Profile_OEXP_SupplierBook.xml`
- Root: `Profile`
- Namespace: `http://effector.hu/schema/ns/profile`
- Platform folder: `Profile`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_SupplierBookSupplierEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\Screen_OEXP_SupplierBookSupplierEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_SupplierBookSupplierEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_SupplierBookSupplierList.xml`

- Path: `C:\Oriana\tesztadatok\round0028-supplierbook\Screen_OEXP_SupplierBookSupplierList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_SupplierBookSupplierList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261210021327.9655 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0028-supplierbook-20261210-0212`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0028-supplierbook-20261210-0212\runtime`
