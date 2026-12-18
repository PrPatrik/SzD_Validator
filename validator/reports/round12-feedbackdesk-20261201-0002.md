# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round12-feedbackdesk`
- Validated package SHA-256: `0bf66c66d69033a9f057c353ceffaef1ec0203f210488351ec42f28380fe5613`
- Current package SHA-256: `0bf66c66d69033a9f057c353ceffaef1ec0203f210488351ec42f28380fe5613`
- Artifacts: 19
- XML files: 17
- SQL files: 2

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 1 |
| `static_integrity` | **FAIL** | 1 |
| `schema_conformance` | **SKIPPED** | 0 |
| `corporate_validator` | **SKIPPED** | 0 |
| `runtime_acceptance` | **SKIPPED** | 0 |

## Schema coverage

- Mode: `unknown`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 0
- Not checkable: **no**
- XML checked / total: 0 / 0
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **SKIPPED**

No runtime test cases were reported.


## Findings by artifact

### `BusinessObject_OEXP_FeedbackDeskEntry.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\BusinessObject_OEXP_FeedbackDeskEntry.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **ERROR**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_DELETED_FIELD_LISTED` | `BusinessObject/Fields/Field[@name='Deleted']` | BusinessObject must not list the system-managed Deleted field in Fields. | Remove the Deleted field from the XML Fields list; require it on the backing database table instead. |

### `Combo_OEXP_FeedbackDeskCategory.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Combo_OEXP_FeedbackDeskCategory.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_FeedbackDeskPriority.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Combo_OEXP_FeedbackDeskPriority.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Combo_OEXP_FeedbackDeskStatus.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Combo_OEXP_FeedbackDeskStatus.xml`
- Root: `ComboDefinition`
- Namespace: `http://effector.hu/schema/ns/combodefinition`
- Platform folder: `ComboDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_FeedbackDeskAll.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Component_OEXP_FeedbackDeskAll.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_FeedbackDeskEdit.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Component_OEXP_FeedbackDeskEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_FeedbackDeskOpen.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Component_OEXP_FeedbackDeskOpen.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_FeedbackDeskAll.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\DataDefinition_OEXP_FeedbackDeskAll.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_FeedbackDeskEdit.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\DataDefinition_OEXP_FeedbackDeskEdit.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_FeedbackDeskOpen.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\DataDefinition_OEXP_FeedbackDeskOpen.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_FeedbackDeskAll.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\DisplayDefinition_OEXP_FeedbackDeskAll.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_FeedbackDeskOpen.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\DisplayDefinition_OEXP_FeedbackDeskOpen.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `Form_OEXP_FeedbackDeskEntry.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Form_OEXP_FeedbackDeskEntry.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **NONE**
- Result: **no findings**

### `MM_OEXP_FeedbackDesk.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\MM_OEXP_FeedbackDesk.xml`
- Root: `MinorMenu`
- Namespace: `http://effector.hu/schema/ns/minormenu`
- Platform folder: `MinorMenu`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_FeedbackDesk_Labels.sql`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\OEXP_FeedbackDesk_Labels.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `static_integrity` | `artifact` | `STATIC_SQL_DANGEROUS_OPERATION` | `line 109` | Potentially destructive SQL operation: DELETE without WHERE. | Review the operation and its scope before building or deploying; no SQL was executed. |

### `OEXP_FeedbackDeskEntry.sql`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\OEXP_FeedbackDeskEntry.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_FeedbackDeskAll.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Screen_OEXP_FeedbackDeskAll.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_FeedbackDeskEdit.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Screen_OEXP_FeedbackDeskEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_FeedbackDeskOpen.xml`

- Path: `C:\Oriana\tesztadatok\round12-feedbackdesk\Screen_OEXP_FeedbackDeskOpen.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **NONE**
- Result: **no findings**

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round12-feedbackdesk-20261201-0002`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round12-feedbackdesk-20261201-0002\runtime`
