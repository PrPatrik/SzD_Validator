# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round10-timertacking`
- Validated package SHA-256: `063dda37d6aca0e581d57da572f332337bc859a89130bd29f1511c33960ccc8b`
- Current package SHA-256: `063dda37d6aca0e581d57da572f332337bc859a89130bd29f1511c33960ccc8b`
- Artifacts: 28
- XML files: 21
- SQL files: 7

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 0 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 11 |
| `corporate_validator` | **PASS** | 1 |
| `runtime_acceptance` | **FAIL** | 1 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 11
- Not checkable: **no**
- XML checked / total: 21 / 21
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **FAIL**
- Full acceptance: **no**
- Restoration: **PASS**
- Connection closure: **PASS**
- lock_retained: **no**
- Detailed report: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round10-timertacking-20261201-1205\runtime\4c410a6281d6464883b705c7eb084b86\report.json`

### Application/API diagnostics

| Operation | HTTP | Reference | SQL type | Table | Column | Constraint | Log lookup | Collection |
|---|---|---|---|---|---|---|---|---|
| Login | 422 | 261201120737.5036 | - | - | - | - | pending | - |
- Cases: PASS: 3, BLOCKED: 9, FAIL: 4

| Criterion | Case | Result | Message |
|---|---|---|---|
| - | T-AC1 | PASS | Observed UI behavior with committed SQL readback. |
| - | T-AC2 | PASS | Observed UI behavior with committed SQL readback. |
| - | T-AC3 | PASS | Observed UI behavior with committed SQL readback. |
| - | T-AC4 | BLOCKED | Complete UI acceptance not established. |
| - | T-AC5 | BLOCKED | Complete UI acceptance not established. |
| - | T-AC6 | BLOCKED | Complete UI acceptance not established. |
| - | T-AC7 | BLOCKED | Complete UI acceptance not established. |
| - | T-AC8 | FAIL | Candidate SQL workflow path failed; inspect sql-integration.json. UI acceptance is separate. |
| - | T-AC9 | BLOCKED | Complete UI acceptance not established. |
| - | T-AC10 | FAIL | Candidate SQL workflow path failed; inspect sql-integration.json. UI acceptance is separate. |
| - | T-AC11 | BLOCKED | SQL guard/query passed; corresponding full UI acceptance remains unverified. |
| - | T-AC12 | FAIL | Candidate SQL workflow path failed; inspect sql-integration.json. UI acceptance is separate. |
| - | T-AC13 | FAIL | Candidate SQL workflow path failed; inspect sql-integration.json. UI acceptance is separate. |
| - | T-AC14 | BLOCKED | SQL guard/query passed; corresponding full UI acceptance remains unverified. |
| - | ID-AC1 | BLOCKED | Complete UI acceptance not established. |
| - | ID-AC2 | BLOCKED | SQL guard/query passed; corresponding full UI acceptance remains unverified. |

## Findings by artifact

### `BusinessObject_OEXP_Employee.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\BusinessObject_OEXP_Employee.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `BusinessObject_OEXP_TimeEntry.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\BusinessObject_OEXP_TimeEntry.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **NONE**
- Result: **no findings**

### `ComboDefinition_OEXP_TimeEntryStatus.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\ComboDefinition_OEXP_TimeEntryStatus.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_ApprovalQueue.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Component_OEXP_ApprovalQueue.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_Employee.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Component_OEXP_Employee.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_EmployeeEdit.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Component_OEXP_EmployeeEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_TimeEntry.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Component_OEXP_TimeEntry.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_WeeklyTimesheet.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Component_OEXP_WeeklyTimesheet.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_Employee.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\DataDefinition_OEXP_Employee.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_TimeEntry.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\DataDefinition_OEXP_TimeEntry.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_TimeEntryApprovalQueue.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\DataDefinition_OEXP_TimeEntryApprovalQueue.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_Employee.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\DisplayDefinition_OEXP_Employee.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_Employee' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_EmployeeEdit' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `DisplayDefinition_OEXP_TimeEntry.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\DisplayDefinition_OEXP_TimeEntry.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **2 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_TimeEntry' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/Links/Link/Screen` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}Screen': [facet 'pattern'] The value 'Screen_OEXP_WeeklyTimesheet' is not accepted by the pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. Source: DisplayDefinition.xsd, element /DisplayDefinition/Links/Link/Screen, pattern '(^$)\|(^Screen[a-zA-Z0-9_]+$)'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `DisplayDefinition_OEXP_TimeEntryApprovalQueue.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\DisplayDefinition_OEXP_TimeEntryApprovalQueue.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Form_OEXP_Employee.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Form_OEXP_Employee.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_Employee' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_TimeEntry.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Form_OEXP_TimeEntry.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_TimeEntry' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `OEXP_Employee.sql`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\OEXP_Employee.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\OEXP_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_prs_ApproveTimeEntries.sql`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\OEXP_prs_ApproveTimeEntries.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_prs_RejectTimeEntries.sql`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\OEXP_prs_RejectTimeEntries.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_prs_SubmitTimeEntry.sql`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\OEXP_prs_SubmitTimeEntry.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_prs_TimeEntryAction.sql`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\OEXP_prs_TimeEntryAction.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_TimeEntry.sql`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\OEXP_TimeEntry.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_ApprovalQueue.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Screen_OEXP_ApprovalQueue.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_ApprovalQueue' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_Employee.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Screen_OEXP_Employee.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_Employee' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_EmployeeEdit.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Screen_OEXP_EmployeeEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_EmployeeEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_TimeEntry.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Screen_OEXP_TimeEntry.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_TimeEntry' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_WeeklyTimesheet.xml`

- Path: `C:\Oriana\tesztadatok\round10-timertacking\Screen_OEXP_WeeklyTimesheet.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_WeeklyTimesheet' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.
- `runtime_acceptance` / `RUNTIME_LOGIN_SESSION_PROBE`: Anonymous session probe was superseded by verified authentication; Login; HTTP 422; reference=261201120737.5036 Fix: Correct the runtime inputs and rerun the requested runtime command.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round10-timertacking-20261201-1205`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round10-timertacking-20261201-1205\runtime`
