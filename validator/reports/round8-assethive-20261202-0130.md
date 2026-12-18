# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round8-assethive`
- Validated package SHA-256: `fb782810fd8c487431a5e50463fdd1e527dee598c520190fb7f3a66dbf868242`
- Current package SHA-256: `fb782810fd8c487431a5e50463fdd1e527dee598c520190fb7f3a66dbf868242`
- Artifacts: 23
- XML files: 20
- SQL files: 3

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 0 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 6 |
| `corporate_validator` | **PASS** | 1 |
| `runtime_acceptance` | **FAIL** | 1 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 6
- Not checkable: **no**
- XML checked / total: 20 / 20
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **FAIL**
- Full acceptance: **no**
- Restoration: **PASS**
- Connection closure: **PASS**
- lock_retained: **no**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round8-assethive-20261202-0130\runtime\faa76f089d9049559cdf106cbb7858e9\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| Login | 422 | 261202013231.2018 | - | - | - | - | pending | - |
- Cases: BLOCKED: 24, FAIL: 1

| Criterion | Case | Result | Message |
|---|---|---|---|
| T-AC1 | T-AC1.1 | BLOCKED | First-start seeding requires a clean database, not the reused category table. |
| T-AC1 | T-AC1.2 | BLOCKED | First-start seeding requires a clean database, not the reused category table. |
| T-AC2 | T-AC2.1 | FAIL | Required UI action is absent or ambiguous: new |
| T-AC2 | T-AC2.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC2 | T-AC2.3 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC2 | T-AC2.4 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC3 | T-AC3.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC3 | T-AC3.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC4 | T-AC4.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC4 | T-AC4.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC4 | T-AC4.3 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC5 | T-AC5.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC5 | T-AC5.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC5 | T-AC5.3 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC6 | T-AC6.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC7 | T-AC7.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC8 | T-AC8.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC8 | T-AC8.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC9 | T-AC9.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC9 | T-AC9.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC10 | T-AC10.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC10 | T-AC10.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC11 | T-AC11.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC11 | T-AC11.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC11 | T-AC11.3 | BLOCKED | A prerequisite failed or safe execution was stopped. |

## Findings by artifact

### `BusinessObject_OEXP_Asset.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\BusinessObject_OEXP_Asset.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `BusinessObject_OEXP_AssetAssignment.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\BusinessObject_OEXP_AssetAssignment.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `BusinessObject_OEXP_AssetCategory.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\BusinessObject_OEXP_AssetCategory.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `ComboDefinition_OEXP_AssetCategory.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\ComboDefinition_OEXP_AssetCategory.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `ComboDefinition_OEXP_AssetStatus.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\ComboDefinition_OEXP_AssetStatus.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_Asset.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Component_OEXP_Asset.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_AssetAssignment.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Component_OEXP_AssetAssignment.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_AssetCategory.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Component_OEXP_AssetCategory.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_Asset.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\DataDefinition_OEXP_Asset.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_AssetAssignment.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\DataDefinition_OEXP_AssetAssignment.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_AssetCategory.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\DataDefinition_OEXP_AssetCategory.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_Asset.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\DisplayDefinition_OEXP_Asset.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_AssetAssignment.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\DisplayDefinition_OEXP_AssetAssignment.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_AssetCategory.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\DisplayDefinition_OEXP_AssetCategory.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Form_OEXP_Asset.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Form_OEXP_Asset.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_Asset' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_AssetAssignment.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Form_OEXP_AssetAssignment.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_AssetAssignment' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_AssetCategory.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Form_OEXP_AssetCategory.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_AssetCategory' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_Asset.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Screen_OEXP_Asset.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_Asset' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_AssetAssignment.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Screen_OEXP_AssetAssignment.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_AssetAssignment' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_AssetCategory.xml`

- Path: `C:\Oriana\tesztadatok\round8-assethive\Screen_OEXP_AssetCategory.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_AssetCategory' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `AssetHive_Table.sql`

- Path: `C:\Oriana\tesztadatok\round8-assethive\sql\AssetHive_Table.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_Asset.sql`

- Path: `C:\Oriana\tesztadatok\round8-assethive\sql\OEXP_Asset.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_AssetAssignment.sql`

- Path: `C:\Oriana\tesztadatok\round8-assethive\sql\OEXP_AssetAssignment.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261202013231.2018 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round8-assethive-20261202-0130`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round8-assethive-20261202-0130\runtime`
