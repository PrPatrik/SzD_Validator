# Oriana Validation Evaluation

- Package: `C:\Oriana\tesztadatok\round7-gamestore`
- Validated package SHA-256: `c5cf069857af1da9bd568d6c0f4640c4b79670cbd284c38f0cc84d7eb7fb3d0b`
- Current package SHA-256: `c5cf069857af1da9bd568d6c0f4640c4b79670cbd284c38f0cc84d7eb7fb3d0b`
- Artifacts: 25
- XML files: 23
- SQL files: 2

## Stage summary

| Stage | Result | Findings |
|---|---:|---:|
| `static_integrity` | **PASS** | 0 |
| `static_integrity` | **PASS** | 0 |
| `schema_conformance` | **PASS** | 9 |
| `corporate_validator` | **FAIL** | 11 |
| `runtime_acceptance` | **SKIPPED** | 0 |

## Schema coverage

- Mode: `platform_compatible`
- Strictly XSD-conformant: **no**
- XSD anchor-pattern warnings: 9
- Not checkable: **no**
- XML checked / total: 23 / 23
- XML invalid / unprocessed: 0 / 0

## Runtime acceptance results

- Result: **SKIPPED**

No runtime test cases were reported.


## Findings by artifact

### `BusinessObject_OEXP_Game.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\BusinessObject_OEXP_Game.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **ERROR**
- Result: **4 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `CORPORATE_VALIDATOR_WARNING` | `-` | BusinessObject_OEXP_Game:  source BusinessObject '' not found! | - |
| `corporate_validator` | `artifact` | `CaptionRequiredRule` | `/BusinessObject/Caption` | BusinessObject_OEXP_Game: The 'Caption' node is empty! | Supply the required caption from the approved specification; do not invent business wording. |
| `corporate_validator` | `artifact` | `GuidRequiredRule` | `/BusinessObject/Guid` | BusinessObject_OEXP_Game: The 'Guid' element is missing! | Add the required identifier using the platform's established GUID convention. |
| `corporate_validator` | `artifact` | `CORPORATE_VALIDATOR_WARNING` | `/BusinessObject/Triggers/Trigger/Condition'` | BusinessObject_OEXP_Game: The '/BusinessObject/Triggers/Trigger/Condition' node has 'SQL' type with a constant value ('SELECT 'true''). | - |

### `BusinessObject_OEXP_Purchase.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\BusinessObject_OEXP_Purchase.xml`
- Root: `BusinessObject`
- Namespace: `http://effector.hu/schema/ns/businessobject`
- Platform folder: `BusinessObject`
- Severity: **ERROR**
- Result: **4 findings**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `CORPORATE_VALIDATOR_WARNING` | `-` | BusinessObject_OEXP_Purchase:  source BusinessObject '' not found! | - |
| `corporate_validator` | `artifact` | `CaptionRequiredRule` | `/BusinessObject/Caption` | BusinessObject_OEXP_Purchase: The 'Caption' node is empty! | Supply the required caption from the approved specification; do not invent business wording. |
| `corporate_validator` | `artifact` | `GuidRequiredRule` | `/BusinessObject/Guid` | BusinessObject_OEXP_Purchase: The 'Guid' element is missing! | Add the required identifier using the platform's established GUID convention. |
| `corporate_validator` | `artifact` | `CORPORATE_VALIDATOR_WARNING` | `/BusinessObject/Triggers/Trigger/Condition'` | BusinessObject_OEXP_Purchase: The '/BusinessObject/Triggers/Trigger/Condition' node has 'SQL' type with a constant value ('SELECT 'true''). | - |

### `Component_OEXP_Game.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Component_OEXP_Game.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_GameEdit.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Component_OEXP_GameEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_GameQTB.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Component_OEXP_GameQTB.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_Purchase.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Component_OEXP_Purchase.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `Component_OEXP_PurchaseEdit.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Component_OEXP_PurchaseEdit.xml`
- Root: `Component`
- Namespace: `http://effector.hu/schema/ns/component`
- Platform folder: `Component`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_Game.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\DataDefinition_OEXP_Game.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_GameQTB.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\DataDefinition_OEXP_GameQTB.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_Purchase.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\DataDefinition_OEXP_Purchase.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DataDefinition_OEXP_PurchaseGrid.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\DataDefinition_OEXP_PurchaseGrid.xml`
- Root: `DataDefinition`
- Namespace: `http://effector.hu/schema/ns/datadefinition`
- Platform folder: `DataDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_Game.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\DisplayDefinition_OEXP_Game.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_Game' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `DisplayDefinition_OEXP_GameQTB.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\DisplayDefinition_OEXP_GameQTB.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **NONE**
- Result: **no findings**

### `DisplayDefinition_OEXP_Purchase.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\DisplayDefinition_OEXP_Purchase.xml`
- Root: `DisplayDefinition`
- Namespace: `http://effector.hu/schema/ns/displaydefinition`
- Platform folder: `DisplayDefinition`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/DisplayDefinition/ControlPanel/Controls/Control/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/displaydefinition}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_Purchase' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: DisplayDefinition.xsd, element /DisplayDefinition/ControlPanel/Controls/Control/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_Game.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Form_OEXP_Game.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_Game' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Form_OEXP_Purchase.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Form_OEXP_Purchase.xml`
- Root: `Form`
- Namespace: `http://effector.hu/schema/ns/form`
- Platform folder: `EditForm`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Form/BusinessObject` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/form}BusinessObject': [facet 'pattern'] The value 'BusinessObject_OEXP_Purchase' is not accepted by the pattern '^BusinessObject([a-zA-Z0-9_])+(\.([a-zA-Z0-9_])+)?$'. Source: Form.xsd, element /Form/BusinessObject, pattern '^BusinessObject([a-zA-Z0-9_])+(\\.([a-zA-Z0-9_])+)?$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `OEXP_Game.sql`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\OEXP_Game.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `OEXP_Purchase.sql`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\OEXP_Purchase.sql`
- Root: `-`
- Namespace: `-`
- Platform folder: `SQL`
- Severity: **NONE**
- Result: **no findings**

### `Screen_OEXP_Game.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Screen_OEXP_Game.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_Game' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_GameEdit.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Screen_OEXP_GameEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_GameEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_GameQTB.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Screen_OEXP_GameQTB.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_GameQTB' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_Purchase.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Screen_OEXP_Purchase.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_Purchase' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `Screen_OEXP_PurchaseEdit.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\Screen_OEXP_PurchaseEdit.xml`
- Root: `Screen`
- Namespace: `http://effector.hu/schema/ns/screen`
- Platform folder: `Screen`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `schema_conformance` | `artifact` | `SCHEMA_XSD_PATTERN_ANCHORS` | `/Screen/Component` | Known XSD resource-name pattern defect: Element '{http://effector.hu/schema/ns/screen}Component': [facet 'pattern'] The value 'Component_OEXP_PurchaseEdit' is not accepted by the pattern '^Component([A-Za-z0-9_]+)$'. Source: Screen.xsd, element /Screen/Component, pattern '^Component([A-Za-z0-9_]+)$'. XSD treats ^ and $ as literal characters; the value matches the intended resource-name pattern. This warning does not mean strict XSD conformance. | Keep the valid XML resource name; review the XSD pattern, not the XML name. Other XSD errors still block validation. |

### `WorkflowOEXPGameShop.1.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\WorkflowOEXPGameShop.1.xml`
- Root: `Workflow`
- Namespace: `http://effector.hu/schema/ns/workflow`
- Platform folder: `Workflow`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `GuidRequiredRule` | `/Workflow/Guid` | WorkflowOEXPGameShop.1: The 'Guid' element is missing! | Add the required identifier using the platform's established GUID convention. |

### `WorkflowOEXPPurchase.1.xml`

- Path: `C:\Oriana\tesztadatok\round7-gamestore\WorkflowOEXPPurchase.1.xml`
- Root: `Workflow`
- Namespace: `http://effector.hu/schema/ns/workflow`
- Platform folder: `Workflow`
- Severity: **WARNING**
- Result: **1 finding**

| Stage | Category | Rule | Location | Message | Suggested fix |
|---|---|---|---|---|---|
| `corporate_validator` | `artifact` | `GuidRequiredRule` | `/Workflow/Guid` | WorkflowOEXPPurchase.1: The 'Guid' element is missing! | Add the required identifier using the platform's established GUID convention. |

### Package configuration

- `corporate_validator` / `CORPORATE_VALIDATOR_VERSION_OUTDATED`: ##[warning]The validator version (1.0.0.1) is not the latest version (2025.09.10.2). Fix: Review validator/XSD version alignment; this warning does not imply an XML repair.

## Run evidence

- Directory: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round7-gamestore-20261201-0001`
- Runtime files: `C:\Oriana\OrianaAI\OrianaAI\OrianaCodeGen\run_data\round7-gamestore-20261201-0001\runtime`
