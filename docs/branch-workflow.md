# Huagong Platform Branch Workflow

## Scope

Use this workflow for the six core modules and any shared platform changes in `huagongxinxihuapingtai`.

## Branch Model

- `main`
  Keep this branch runnable and releasable at all times.
- `codex/module-1-risk-report-<topic>`
  Use for risk report work.
- `codex/module-2-contract-review-<topic>`
  Use for contract review work.
- `codex/module-3-portrait-<topic>`
  Use for safety portrait work.
- `codex/module-4-micro-classroom-<topic>`
  Use for micro classroom work.
- `codex/module-5-training-agent-matrix-<topic>`
  Use for training agent matrix work.
- `codex/module-6-inspect-<topic>`
  Use for inspect center work.
- `codex/shared-<topic>`
  Use for changes that touch common code such as `app.py`, `core/`, shared templates, shared auth, or shared SQL.
- `codex/hotfix-<topic>`
  Use for urgent production-style fixes that should merge back quickly.

## Rules

1. Keep one branch focused on one delivery objective.
2. Branch from `main`, not from another feature branch, unless the user explicitly wants stacked work.
3. If a task touches both a module and common infrastructure, prefer `codex/shared-<topic>`.
4. Do not rewrite older SQL migration files on a feature branch. Add a new numbered SQL file and update `database/mysql/99_all.sql`.
5. Run targeted tests on every branch. Run full `python -m unittest discover -s tests` when shared code changes.
6. Merge back only after the branch is runnable locally.

## Recommended Flow

1. Refresh local `main`.
2. Create a task branch from `main`.
3. Implement code, SQL, and tests in the same branch.
4. Run module-specific verification.
5. Run shared verification if common files changed.
6. Merge back into `main` after review or local acceptance.

## Command Sequence

Run these commands after Git is installed and the folder is initialized as a repository:

```powershell
git init -b main
git add .
git commit -m "Initial import"

git checkout main
git pull --ff-only
git checkout -b codex/module-6-inspect-upload
```

For a shared change:

```powershell
git checkout main
git pull --ff-only
git checkout -b codex/shared-auth-permissions
```

After finishing a branch:

```powershell
git add .
git commit -m "Implement inspect upload permissions"
git checkout main
git merge --no-ff codex/module-6-inspect-upload
```

## Verification Expectations By Branch

- Module branch:
  Run the edited module tests first, then smoke-check the module route.
- Shared branch:
  Run the relevant targeted tests and then full `unittest` discovery.
- Branches with SQL:
  Apply the new SQL locally and verify the affected tables or seed data.

## Current Limitation

This workspace is not yet a Git repository and the current shell does not have `git` available. Before using this workflow, do both:

1. Install Git or make `git.exe` available in `PATH`.
2. Initialize this folder as a Git repository with `main` as the default branch.
