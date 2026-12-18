# AssetHive Stage 4 Test Plan

## Status and Source

- Plan ID: ASSETHIVE-STAGE4-001; version: 1; date: 2026-11-10.
- Plan status: DRAFT / NOT EXECUTED. This document defines tests, not test results.
- Source: `C:\Oriana\ElteAI\ai-research-codes\rounds\round-0008\01-spec.md`.
- The requested `round-0008\spec` directory does not exist; the source above is the round's specification.
- Source specification status: DRAFT. Only Aron's human review may promote it to ACCEPTED; this plan does not do so.
- Candidate: `C:\Oriana\tesztadatok\round8-assethive`.
- Planning baseline package SHA-256: `387b6b8867021adec0c00027046b495d0f6282b290c70686c6b3277df08932ae`.
- Intended isolated target: `betanulo-new-test`, Betanulo / ORIANAINT21 / New. Reverify isolation, platform version and exact target fingerprint before execution.
- Required business criteria: T-AC1 through T-AC11, with the subcases below.

## Execution Preconditions

1. Freeze the specification, candidate, this plan, executable cases and target configuration. Record SHA-256 values before execution and verify them again at close. A changed package invalidates the planning baseline and requires review/rebinding.
2. Record the observed platform version. Do not claim compatibility with another version based on this run. Keep source approval and technical test results separate.
3. Use an isolated, restorable database/XML environment and an exclusive execution lock. Capture the original XML bytes, SQL schema, existing business rows and relevant row counts without credentials or unrelated personal data.
4. Inspect the complete schema with VIEW DEFINITION. Verify all three owned tables and their GUID primary keys, datetime2 audit columns, required fields and FKs. Record enabled triggers, integrations and other side effects before allowing writes.
5. Recheck the previously observed installation gap: OEXP_Asset and OEXP_AssetAssignment were absent; OEXP_AssetCategory already existed. This is historical evidence, not an assumption about the next run.
6. Do not blindly execute AssetHive_Table.sql: it contains unconditional CREATE TABLE and seed INSERT statements. Use a reviewed deployment/restore strategy on a fresh isolated clone, or a separately reviewed migration. Do not drop the existing category table merely to make deployment succeed.
7. Test T-AC1 on a clean first-start database before adding any fixtures. An existing database with categories cannot prove first-run initialization.
8. Resolve actual screen routes, component bindings, action identifiers and unique DOM selectors from the candidate and running application. asset_categories, asset_list and asset_detail are specification roles, not assumed SPA route strings. Verify that detail/issue/return/bulk actions exist; an absent required feature is a failure, not grounds to omit its case.
9. Approve the exact target, plan hash, deployment and test-write scopes separately. Running Stage 4 alone must not silently disable the production chain's DACPAC gate or claim complete Stage 3 coverage.
10. Require a reviewed cleanup manifest covering all created GUIDs and changed original rows. Stop before writes if rollback, ownership or isolation cannot be established.

## Fixture Set

Use a unique run marker such as `ah_<run-id>` in test-owned names and keep the exact generated GUIDs in an ownership manifest. Never use category names or row-name prefixes alone as authority to delete data.

| Fixture | Initial state | Purpose |
|---|---|---|
| Six seed categories | Notebook, Monitor, Printer, Projector, Dock, License | T-AC1; capture existing GUIDs and ColorCodes, do not overwrite seeds |
| C_TEMP | New test-owned category, unique Name, ColorCode #123456 | Category create/edit/delete without references |
| C_REF | New test-owned category with one test-owned Asset | Referenced-category deletion protection |
| A_NOTE | Notebook, Available, manufacturer Maker-A | Asset persistence, issue, duplicate issue, return |
| A_MON | Monitor, Available, manufacturer Maker-B | Independent filter and bulk-selection control |
| A_SERVICE | Notebook, ServicePending, manufacturer Maker-A | Filter and forbidden-issue tests |
| A_RETIRED | Notebook, Retired, manufacturer Maker-B | Forbidden-issue test |
| A_LIC | License, valid Status, LicenseQuantity 2 | Capacity boundary, return and reuse |
| A_BULK | Notebook, Available | Bulk transition test independent of A_NOTE |
| Assignees | Free-text names ah_<run-id>_A, _B and _C | No invented Employee entity or employee FK |

Create valid business fixtures through the application when testing business behavior. If setup requires SQL, label it as setup, record it separately, and do not count direct SQL insertion as proof that a form or action works. Reset or recreate owned fixtures between cases so previous transitions do not determine the next case's result.

## Test Cases

### T-AC1: First-Start Categories

- T-AC1.1: On the fresh target, execute the reviewed first deployment/start and open the category screen. Compare all category rows with the expected six-name set; require exactly six, no missing names and no duplicates.
- T-AC1.2: Verify every seeded ColorCode is non-empty and all six values are distinct; confirm the category list displays the seeded rows. Do not require particular hex values, which the specification does not fix.
- Evidence: before/after counts, six GUID/Name/ColorCode tuples, startup/deployment journal and a rendered category-list screenshot. A smoke check of only one seed is not sufficient coverage.

### T-AC2: Category CRUD and Reference Protection

- T-AC2.1: Create C_TEMP using the category screen's inline create control. Save, reload and verify its Name and ColorCode in both UI and SQL; verify its colour swatch matches the stored value.
- T-AC2.2: Inline-edit both fields, save and reload. Require the same GUID with the new persisted values and updated visible swatch.
- T-AC2.3: Delete unreferenced C_TEMP through the UI. Require it to disappear from normal active listings and no active references to remain; accept the platform's established logical-delete convention without demanding a physical DELETE.
- T-AC2.4: Create C_REF and an Asset that references it. Attempt category deletion through the UI. Require an observable rejection, the category to remain active, and the Asset's CategoryId to remain valid and unchanged.
- Additional contract checks: reject blank required Name/ColorCode and duplicate category Name. Record these separately from the four core CRUD subcases.
- Evidence: UI actions/messages, reload screenshots and exact-key SQL snapshots before and after each operation. A database FK error without a usable UI rejection does not establish successful UI behavior.

### T-AC3: Asset Persistence and Database Contract

- T-AC3.1: Create A_NOTE through the asset UI with category Notebook, Name containing the run marker, Manufacturer Maker-A, Model Model-1, SerialNumber SN-<run-id>, ServiceTag TAG-<run-id>, PurchaseDate 2026-01-15 and WarrantyExpiry 2028-01-15. Save and reopen its detail.
- Require a generated GUID Id, CategoryId equal to the selected category's GUID, all entered fields persisted, and Status in Issued/Available/ServicePending/Retired. Compare dates using the UI's documented date/time interpretation, not a guessed timezone conversion.
- T-AC3.2: Verify the three table definitions use uniqueidentifier primary keys, the required CategoryId/AssetId FKs and non-null datetime2 CreatedAt/UpdatedAt columns with the specified defaults. Verify audit timestamps are populated on created rows. Do not introduce integer identities or invent an UpdatedAt-on-every-edit rule absent from the source.
- Evidence: form submission outcome, detail reload, exact-key row comparison and SQL schema/default/FK metadata. Static metadata alone cannot pass T-AC3.1.

### T-AC4: LicenseQuantity Rules

- T-AC4.1: Create a License Asset with LicenseQuantity 2; save and reload, requiring integer 2 in SQL.
- T-AC4.2: In independent UI attempts, submit a License Asset with missing/null, zero and negative LicenseQuantity. Require rejection and no committed invalid Asset for each attempt.
- T-AC4.3: Save a non-License Asset and verify LicenseQuantity IS NULL. If the UI allows entering a quantity, it must either reject the inconsistent input or clear it before a successful save; it must not persist a non-null quantity for a non-License Asset.
- Evidence: validation messages, per-attempt row counts, persisted quantity and category binding. An unclickable save control counts as rejection only with a visible validation reason and verified absence of a committed row.

### T-AC5: Asset List, Filters, Badge and Detail

- T-AC5.1: With A_NOTE, A_MON and A_SERVICE present, apply Category, Status and Manufacturer filters separately; verify each returns the exact expected subset of owned fixtures and excludes the other owned controls.
- T-AC5.2: Apply a combined Category=Notebook, Status=Available, Manufacturer=Maker-A filter; require A_NOTE and exclude A_MON/A_SERVICE. Clear filters and verify the owned controls reappear. Do not assume unrelated baseline rows are absent on a reused target.
- T-AC5.3: Compare the rendered category badge colour with the selected category's ColorCode, allowing equivalent CSS colour serialization. Open A_NOTE from the list; require the correct asset detail, matching GUID and stored fields, with issue/return actions exposed as appropriate.
- Evidence: filter values, rendered row GUIDs or stable record bindings, badge computed colour, detail identity and screenshots. HTTP 200 or an empty container does not prove rendering.

### T-AC6: Issue a Non-License Asset

- T-AC6.1: Confirm A_NOTE is Available with zero active assignments. From asset detail, issue it to the free-text assignee A.
- Require exactly one new assignment with a generated GUID, matching AssetId, EmployeeName A, populated IssuedAt/audit timestamps and ReturnedAt IS NULL. Require the same Asset's Status to become Issued automatically and remain so after reload.
- Evidence: actual UI action, response, before/after exact-key Asset and assignment rows, and refreshed detail. A SQL fixture insertion or a manually edited Status cannot pass this case.

### T-AC7: Reject a Second Non-License Issue

- T-AC7.1: With T-AC6's assignment active, attempt another issue of the same Asset to assignee B through the UI/action path.
- Require rejection, exactly one active assignment, unchanged first-assignment data and Status still Issued. No second committed assignment may be hidden by the screen.
- Evidence: visible rejection or action error, pre/post SQL rows and refreshed UI. If the button is hidden, verify that the application action itself also refuses the duplicate through its authorized action path; do not substitute a direct SQL insert.

### T-AC8: License Capacity Boundary

- T-AC8.1: With A_LIC quantity 2 and zero active assignments, issue to A and then B. Both must succeed, with two distinct active assignment GUIDs.
- T-AC8.2: Attempt a third issue to C. Require rejection, active count still 2 and no committed third assignment. Do not change LicenseQuantity to manufacture capacity.
- Evidence: each action's UI/API outcome and active assignments where ReturnedAt IS NULL. The specification does not define the automatic Status of a partially issued License; do not invent that assertion.

### T-AC9: Return and Restore Availability/Capacity

- T-AC9.1: Return A_NOTE's active assignment through the application. Require ReturnedAt populated on that same assignment, zero remaining active assignments and automatic Asset Status Available after reload. Preserve the history row and its identity.
- T-AC9.2: Starting with A_LIC at capacity 2, return exactly one active assignment. Require active count 1 and populated ReturnedAt on the returned row; issue to C and require success with active count restored to 2. A further issue must again be rejected.
- Evidence: before/after assignment GUIDs, timestamps, Asset state, refreshed UI and each action result. Never simulate return by deleting history or directly updating ReturnedAt.

### T-AC10: Prohibited Issue States

- T-AC10.1: Attempt an issue of A_SERVICE and A_RETIRED, independently. Require rejection, unchanged Status and zero new active assignments in each case.
- T-AC10.2: Repeat the ServicePending/Retired checks on test-owned License Assets with unused positive capacity. Capacity must not bypass the prohibited-state rule.
- Evidence: action availability/rejection, unchanged Asset values and pre/post assignment counts. A missing button alone is not proof of action-level protection.

### T-AC11: Bulk Retire Protection

- T-AC11.1: Issue A_BULK. Select it in the actual multi-row list action and attempt Status=Retired. Require rejection for the actively issued Asset, its Status unchanged and its active assignment intact.
- T-AC11.2: Include both an actively issued Asset and an Available control in a mixed selection. The issued Asset must not become Retired. Record the control's outcome; the source does not specify whether the whole batch must be atomic, so do not impose an all-or-nothing assertion.
- T-AC11.3: Return the issued Asset through the application. Select at least two eligible owned Assets and apply the same bulk Retired action. Require success and persisted Retired status on both after reload, with no active assignments.
- Evidence: selected record identities, bulk action payload/outcome, per-record SQL comparisons and refreshed list. Repeated individual edits are not a bulk-action test.

## Order, Evidence and Verdict

Execute first-start T-AC1 before creating fixtures, then T-AC2/3/4/5. Run the non-License T-AC6/7/9.1 sequence, License T-AC8/9.2 sequence, independent T-AC10 cases and finally T-AC11. Take a new baseline or restore owned fixture state between independent subcases.

Generate machine-readable results and the Markdown report from the same execution data, without manual insertion of PASS results. Record source/package/plan/target hashes, platform version, case/criterion IDs, timestamps, actual UI and SQL observations, screenshot/response paths, failures, cleanup and restoration status. Redact secrets and unrelated personal data.

| Result | Meaning |
|---|---|
| PASS | Every assertion of the executed case passed with the required evidence |
| FAIL | The case executed and demonstrated a violation, including an absent required UI feature on a valid ready deployment |
| BLOCKED | A known prerequisite, safe fixture setup, approval or required adapter capability is unavailable |
| ERROR | Execution/transport failed without establishing the expected business result |
| SKIPPED | Not executed because a predecessor or gate did not permit execution; never treat as PASS |

A criterion passes only when all its required subcases pass. Missing, blocked, errored or skipped cases prevent full Stage 4 acceptance. Connection success, matching deployed XML, table existence, setup SQL and partial smoke results never imply full acceptance. Restoration failure must remain visible and prevents a clean successful run even when business assertions passed. A technical PASS does not promote the DRAFT source specification to ACCEPTED.

## Cleanup and Recovery

- Journal generated GUIDs and original changed values before each mutation. Treat every uncertain save as potentially committed; inspect exact keys before retrying or cleaning up.
- Prefer restoring the isolated pre-run database/XML snapshot after collecting evidence. Verify the restored schema, original XML bytes, baseline rows and relevant counts, then release the execution lock.
- If row-level cleanup is reviewed instead, remove only manifest-owned test data in FK order: assignments, assets, then test-created categories. Do not delete the six baseline seed categories, unrelated assets or unknown concurrent rows. Include test-owned drafts in reconciliation.
- Capture and review audit/integration side effects; compensating data edits do not necessarily reverse them. Do not assert rollback completeness merely because the visible row disappeared.
- Stop on concurrent changes, ownership mismatch or ambiguous deployment/cleanup. Emit MANUAL_REQUIRED, preserve evidence and do not blindly drop tables, replay SQL or retry saves.

## Current Runner Compatibility

This document is a specification-derived acceptance design, NOT a valid AcceptancePlan JSON and NOT proof that the suite can already run.

| Existing component | Usable scope | Remaining work for AssetHive |
|---|---|---|
| ReadOnlySmokePlan | A verified screen plus one exact-key record, including a string GUID binding | Bind real routes/selectors and discovered seed GUIDs; add set/count checks for complete T-AC1 coverage |
| ControlledFormPlan | Exactly one saved and one required-rejected case on an isolated single table | Its adapter requires int/bigint primary keys and rejects FKs; cannot run the specified GUID/FK entities safely |
| SpecificationRuntimeRunner | Hash/approval/target binding, smoke/form orchestration and reviewed deployment/restore | Needs reviewed AssetHive action/case support, multi-entity GUID fixtures, per-subcase evidence and cleanup before claiming T-AC1 through T-AC11 |

Do not set single_table_no_side_effects=true for this schema, replace GUID keys with integers, remove FKs, map an entire business criterion to an insufficient one-record smoke, or fabricate an executable plan to satisfy configuration validation. Do not remove the DACPAC gate from the normal chain as part of this test-plan task.

Before a future execution, implement/review the missing adapter support, bind actual UI controls and SQL expectations, prepare hashed executable inputs and rollback evidence, and approve the precise isolated target and write scope. Until then, the unimplemented business cases are BLOCKED rather than passed.