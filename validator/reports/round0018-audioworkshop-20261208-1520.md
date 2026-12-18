# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round0018-audioworkshop`
- Validated package SHA-256: `f16665a5c90c55e4a17423b597fcd19a35150b1f218578415eb5d8fc302afeec`
- Current package SHA-256: `f16665a5c90c55e4a17423b597fcd19a35150b1f218578415eb5d8fc302afeec`
- Artifacts: 32
- XML files: 29
- SQL files: 3

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 1 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 12 |
| `corporate_validator` | **PASS** | 1 |
| `runtime_acceptance` | **FAIL** | 1 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 12
- Not checkable: **no**
- XML checked / total: 29 / 29
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **FAIL**
- Full acceptance: **no**
- Restoration: **PASS**
- Connection closure: **PASS**
- lock_retained: **no**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0018-audioworkshop-20261208-1520\runtime\afaa567d40164818aa2679d886e60542\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| Login | 422 | 261208152057.4801 | - | - | - | - | pending | - |
- Cases: PASS: 14, FAIL: 12, BLOCKED: 7

| Criterion | Case | Result | Message |
|---|---|---|---|
| - | T-AC1 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC2 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC3 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC4 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC5 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC6 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC7 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC8 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC9 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC10 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC11 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC12 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC13 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC14 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC15 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC16 | PASS | Native UI and required committed SQL evidence verified. |
| - | T-AC17 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC18 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC19 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC20 | BLOCKED | Native binding or prerequisite fixture is unavailable at wait_for_requests. |
| - | T-AC21 | BLOCKED | Native binding or prerequisite fixture is unavailable at wait_for_requests. |
| - | T-AC22 | BLOCKED | Native binding or prerequisite fixture is unavailable at wait_for_requests. |
| - | T-AC23 | BLOCKED | Native binding or prerequisite fixture is unavailable at wait_for_requests. |
| - | T-AC24 | BLOCKED | Native binding or prerequisite fixture is unavailable at wait_for_requests. |
| - | T-AC25 | BLOCKED | Native binding or prerequisite fixture is unavailable at wait_for_requests. |
| - | T-AC26 | BLOCKED | Native binding or prerequisite fixture is unavailable at wait_for_requests. |
| - | T-AC27 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC28 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC29 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC30 | FAIL | Valid UI save did not create exactly one active identity. |
| - | T-AC31 | FAIL | Valid UI save did not create exactly one active identity. |
| - | X-AC-LOCALIZATION | PASS | Native UI and required committed SQL evidence verified. |
| - | X-AC-RELATIONSHIP | PASS | Native UI and required committed SQL evidence verified. |

## Findings by artifact

### `BusinessObject_OEXP_AudioWorkshopEpisode.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\BusinessObject_OEXP_AudioWorkshopEpisode.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `BusinessObject_OEXP_AudioWorkshopSegment.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\BusinessObject_OEXP_AudioWorkshopSegment.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_AudioWorkshopEpisode.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Combo_OEXP_AudioWorkshopEpisode.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_AudioWorkshopSegmentType.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Combo_OEXP_AudioWorkshopSegmentType.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_AudioWorkshopEpisodeEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Component_OEXP_AudioWorkshopEpisodeEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_AudioWorkshopEpisodeList.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Component_OEXP_AudioWorkshopEpisodeList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_AudioWorkshopRundownEpisode.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Component_OEXP_AudioWorkshopRundownEpisode.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_AudioWorkshopRundownSegment.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Component_OEXP_AudioWorkshopRundownSegment.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_AudioWorkshopSegmentEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Component_OEXP_AudioWorkshopSegmentEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_AudioWorkshopSegmentList.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Component_OEXP_AudioWorkshopSegmentList.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_AudioWorkshopEpisodeEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DataDefinition_OEXP_AudioWorkshopEpisodeEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_AudioWorkshopEpisodeList.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DataDefinition_OEXP_AudioWorkshopEpisodeList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_AudioWorkshopRundownEpisode.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DataDefinition_OEXP_AudioWorkshopRundownEpisode.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_AudioWorkshopRundownSegment.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DataDefinition_OEXP_AudioWorkshopRundownSegment.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_AudioWorkshopSegmentEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DataDefinition_OEXP_AudioWorkshopSegmentEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_AudioWorkshopSegmentList.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DataDefinition_OEXP_AudioWorkshopSegmentList.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_AudioWorkshopEpisodeList.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DisplayDefinition_OEXP_AudioWorkshopEpisodeList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_AudioWorkshopEpisode' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_AudioWorkshopEpisodeEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `DisplayDefinition_OEXP_AudioWorkshopRundownEpisode.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DisplayDefinition_OEXP_AudioWorkshopRundownEpisode.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_AudioWorkshopRundownSegment.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DisplayDefinition_OEXP_AudioWorkshopRundownSegment.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_AudioWorkshopSegmentList.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\DisplayDefinition_OEXP_AudioWorkshopSegmentList.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_AudioWorkshopSegment' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_AudioWorkshopSegmentEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_AudioWorkshopEpisode.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Form_OEXP_AudioWorkshopEpisode.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_AudioWorkshopEpisode' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_AudioWorkshopSegment.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Form_OEXP_AudioWorkshopSegment.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_AudioWorkshopSegment' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `MM_OEXP_AudioWorkshop.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\MM_OEXP_AudioWorkshop.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_AudioWorkshop_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\OEXP_AudioWorkshop_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_SQL_DANGEROUS_OPERATION` | `line 167` | Potentially destructive SQL operation: DELETE without WHERE. | Review the operation and its scope before building or deploying; no SQL was executed. |

### `OEXP_AudioWorkshopEpisode.sql`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\OEXP_AudioWorkshopEpisode.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_AudioWorkshopSegment.sql`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\OEXP_AudioWorkshopSegment.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Profile_OEXP_AudioWorkshop.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Profile_OEXP_AudioWorkshop.xml`
- Root: `Profile`
- Namespace: `http://effector.hu/schema/ns/profile`
- Platform folder: `Profile`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_AudioWorkshopEpisodeEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Screen_OEXP_AudioWorkshopEpisodeEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_AudioWorkshopEpisodeEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_AudioWorkshopEpisodeList.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Screen_OEXP_AudioWorkshopEpisodeList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_AudioWorkshopEpisodeList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_AudioWorkshopRundown.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Screen_OEXP_AudioWorkshopRundown.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Splits/Split/Component1` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component1': [facet 'pattern'] The value 'Component_OEXP_AudioWorkshopRundownEpisode' is not accepted by the pattern '([0-9]+)\|(^Component([A-Za-z0-9_]+)$)'. Source: Screen.xsd, element /Screen/Splits/Split/Component1, pattern '([0-9]+)\|(^Component([A-Za-z0-9_]+)$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Splits/Split/Component2` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component2': [facet 'pattern'] The value 'Component_OEXP_AudioWorkshopRundownSegment' is not accepted by the pattern '([0-9]+)\|(^Component([A-Za-z0-9_]+)$)'. Source: Screen.xsd, element /Screen/Splits/Split/Component2, pattern '([0-9]+)\|(^Component([A-Za-z0-9_]+)$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_AudioWorkshopSegmentEdit.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Screen_OEXP_AudioWorkshopSegmentEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_AudioWorkshopSegmentEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_AudioWorkshopSegmentList.xml`

- Path: `C:\Oriana\tesztadatok\round0018-audioworkshop\Screen_OEXP_AudioWorkshopSegmentList.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_AudioWorkshopSegmentList' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261208152057.4801 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0018-audioworkshop-20261208-1520`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round0018-audioworkshop-20261208-1520\runtime`
