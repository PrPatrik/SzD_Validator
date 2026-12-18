# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round0025-warrantyclaim`
- Validated package SHA-256: `f0c70c2b40c69c60afd532d97cbe63659330d8c899b7529246bbfaacb78c3e79`
- Current package SHA-256: `f0c70c2b40c69c60afd532d97cbe63659330d8c899b7529246bbfaacb78c3e79`
- Artifacts: 14
- XML files: 12
- SQL files: 2

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 2 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 5 |
| `corporate_validator` | **PASS** | 2 |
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
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0025-warrantyclaim-20261210-0134\runtime\a72c578ee6c34503a7a036260bca8675\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| Login | 422 | 261210013506.4986 | - | - | - | - | pending | - |
- Cases: PASS: 18, BLOCKED: 3

| Criterion | Case | Result | Message |
|---|---|---|---|
| T-AC1 | T-AC1 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC2 | T-AC2 | PASS | Native UI and required committed SQL evidence verified. |
| T-AC3 | T-AC3 | PASS | Native UI and required committed SQL evidence verified. |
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
| T-AC17 | T-AC17 | BLOCKED | DateRange_ReportedOn is declared in XML, but no reviewed native date-range start/end binding is available; inclusive boundary and combined-date filtering remain unverified. |
| T-AC18 | T-AC18 | BLOCKED | DateRange_ReportedOn is declared in XML, but no reviewed native date-range start/end binding is available; inclusive boundary and combined-date filtering remain unverified. |
| T-AC19 | T-AC19 | BLOCKED | Current-language list exercised; a reviewed HU/EN native session-switch binding is unavailable. |
| X-AC-LOCALIZATION | X-AC-LOCALIZATION | PASS | Native UI and required committed SQL evidence verified. |
| X-AC-DELETED | X-AC-DELETED | PASS | Native UI and required committed SQL evidence verified. |

## Findings by artifact

### `BusinessObject_OEXP_WarrantyClaimClaim.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\BusinessObject_OEXP_WarrantyClaimClaim.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `CORPORATE_VALIDATOR_WARNING` | `/BusinessObject/Fields/Field/DefaultValue'` | BusinessObject_OEXP_WarrantyClaimClaim: The '/BusinessObject/Fields/Field/DefaultValue' node is missing 'default' attribute! | - |

### `Combo_OEXP_WarrantyClaimStatus.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\Combo_OEXP_WarrantyClaimStatus.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_WarrantyClaimClaimEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\Component_OEXP_WarrantyClaimClaimEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_WarrantyClaimClaimList.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\Component_OEXP_WarrantyClaimClaimList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_WarrantyClaimClaimEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\DataDefinition_OEXP_WarrantyClaimClaimEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_WarrantyClaimClaimList.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\DataDefinition_OEXP_WarrantyClaimClaimList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_WarrantyClaimClaimList.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\DisplayDefinition_OEXP_WarrantyClaimClaimList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **3 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_REFERENCE` | `Control/ComboDefinition` | External reference 'ComboDateRange' is not present in this package; target availability is unverified. | Verify the resource in the target environment or correct the reference. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_WarrantyClaimClaim' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_WarrantyClaimClaimEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_WarrantyClaimClaim.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\Form_OEXP_WarrantyClaimClaim.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_WarrantyClaimClaim' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `MM_OEXP_WarrantyClaim.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\MM_OEXP_WarrantyClaim.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_WarrantyClaim_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\OEXP_WarrantyClaim_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_SQL_DANGEROUS_OPERATION` | `line 89` | Potentially destructive SQL operation: DELETE without WHERE. | Review the operation and its scope before building or deploying; no SQL was executed. |

### `OEXP_WarrantyClaimClaim.sql`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\OEXP_WarrantyClaimClaim.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Profile_OEXP_WarrantyClaim.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\Profile_OEXP_WarrantyClaim.xml`
- Root: `Profile`
- Namespace: `http://effector.hu/schema/ns/profile`
- Platform folder: `Profile`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_WarrantyClaimClaimEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\Screen_OEXP_WarrantyClaimClaimEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_WarrantyClaimClaimEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_WarrantyClaimClaimList.xml`

- Path: `C:\Oriana\tesztadatok\round0025-warrantyclaim\Screen_OEXP_WarrantyClaimClaimList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_WarrantyClaimClaimList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261210013506.4986 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0025-warrantyclaim-20261210-0134`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0025-warrantyclaim-20261210-0134\runtime`
