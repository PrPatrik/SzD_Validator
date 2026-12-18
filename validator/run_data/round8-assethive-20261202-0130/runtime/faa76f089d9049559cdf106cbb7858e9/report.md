# Round8 AssetHive Deploy Test

- Status: **FAIL**
- Package SHA-256: `fb782810fd8c487431a5e50463fdd1e527dee598c520190fb7f3a66dbf868242`
- Target: `betanulo-new-test`
- Mode: `business`
- Restore: **PASS**

| Check | Result |
|---|---|
| baseline | PASS |
| schema | PASS |
| xml | PASS |
| category_preserved | PASS |
| baseline_restored | PASS |
| fixture_cleanup | PASS |
| deployment_close | PASS |
| connection_close | PASS |
| package_unchanged | PASS |
| plan_unchanged | PASS |

## Business Cases

| Case | Result | Note |
|---|---|---|
| T-AC1.1 | BLOCKED | First-start seeding requires a clean database, not the reused category table. |
| T-AC1.2 | BLOCKED | First-start seeding requires a clean database, not the reused category table. |
| T-AC2.1 | FAIL | Required UI action is absent or ambiguous: new |
| T-AC2.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC2.3 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC2.4 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC3.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC3.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC4.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC4.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC4.3 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC5.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC5.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC5.3 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC6.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC7.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC8.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC8.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC9.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC9.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC10.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC10.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC11.1 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC11.2 | BLOCKED | A prerequisite failed or safe execution was stopped. |
| T-AC11.3 | BLOCKED | A prerequisite failed or safe execution was stopped. |

## Scope

Business mode performs real UI actions and exact-key SQL readback. The existing category rows are preserved; only journaled test-owned GUIDs are cleaned up. A reused target cannot establish first-start seeding; those cases remain BLOCKED. Missing actions or violated assertions are FAIL, not substituted with SQL business writes.
Only the two missing tables are temporarily created; candidate XML is backed up and restored. A successful deployment or cleanup alone is not full Stage 4 acceptance.
