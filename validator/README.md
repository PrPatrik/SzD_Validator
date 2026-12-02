# Oriana Validation Prototype

Deterministic, four-stage validation prototype for generated Oriana application
packages (XML and SQL artifacts). It validates supplied artifacts and executes
supplied acceptance tests; it is not a complete AI application generator or an
automatic test generator.

## Validation Stages

The ordered chain stops progression when an earlier gate does not permit continuation:

1. **Static integrity:** package structure, artifact identity and references.
2. **Schema conformance:** XML validation against the supplied Oriana XSD bundle.
3. **Corporate validation:** the external Oriana Validator, with matching DACPAC
   and successful SQL-build evidence for the complete validation profile.
4. **Runtime acceptance:** deployment to an explicitly approved isolated target,
   application-specific browser/SQL checks, fixture cleanup and verified restoration.

Results distinguish `PASS`, `FAIL`, `ERROR`, `BLOCKED` and `SKIPPED`.

## Repository Guide

- [`src/oriana_codegen`](src/oriana_codegen): the validation framework itself:
  the four-stage chain, the shared result model, and the CLI entry point.
- [`measurement`](measurement): a controlled, one-defect-per-case detection-accuracy
  benchmark (`defect_matrix.py`) covering Stages 1–3, with its measured results.
- [`runtime`](runtime): example (non-secret) configuration files showing the shape
  of the local runtime target, smoke, forms and acceptance-plan configuration.
- `deploy_tests`: **not included in this snapshot.** In the full project, this
  directory holds the application-specific Stage 4 acceptance test files: one
  Python program per generated candidate package, written against the shared
  `oriana_codegen` runtime-acceptance contract (deployment, browser/SQL checks,
  fixture cleanup and restoration). The validator itself does not generate these
  tests; each one is a reviewed, explicit input selected for a specific package.

## Local Installation

Use Python **3.11 or newer**.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[runtime]" pytest
.\.venv\Scripts\python.exe -m oriana_codegen.cli --help
```

The runtime extra installs Paramiko and Playwright. Before running browser tests,
install Playwright's Chromium binary:

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

Installing these dependencies does not provide an Oriana platform, corporate
Validator executable, XSD bundle, platform DACPAC or private access credentials.
Those are external prerequisites, not bundled services.

## Validating a Package

Start with static validation, which does not connect to or deploy an application:

```powershell
.\.venv\Scripts\python.exe -m oriana_codegen.cli validate C:\path\to\candidate --stage static_integrity
```

For schema validation, supply the matching XSD bundle through `--xsd-dir` or
`ORIANA_XSD_DIR`. Corporate validation additionally needs the external Validator
and its configuration, matching DACPAC directory and verified build manifest.
Runtime acceptance needs an approved, isolated target and an application-specific
test file (see `runtime/*.example.json` for the configuration shape); that test
file is the kind of artifact the full project keeps under `deploy_tests`.

Copy `.env_example` to `.env` and fill in the paths relevant to your environment;
never commit `.env`, `runtime.local.json` or `runtime.credentials`.
