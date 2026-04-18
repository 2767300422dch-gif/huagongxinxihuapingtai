# Legacy `risk_system` Mapping

## Scope

This document maps the old `risk_system` database from the legacy risk report project into the new `huagong_platform` schema.

Source database:

- database name: `risk_system`
- source tables:
  - `users`
  - `project`
  - `report`
  - `report_content`
  - `report_personnel`

Target database:

- database name: `huagong_platform`
- target domains:
  - `sys_*`
  - `ops_*`
  - `risk_report_*`
  - `sys_files`

## Current Source Facts

Observed on `2026-04-07`:

- `users`: 202 rows
- `project`: 26 rows
- `report`: 6 rows
- `report_content`: 293 rows
- `report_personnel`: 19 rows
- `project.product_code`: only `risk_control`

Important note:

- the old system is account-centric
- the new platform is organization-centric
- the old passwords are stored as plain text
- the new schema expects `password_hash`

## Mapping Rules

### 1. Legacy users -> `sys_users`

Rules:

- `users.id` -> logical trace only, not reused as target PK
- `users.username` -> `sys_users.login_name`
- `users.password` -> `sys_users.password_hash` with prefix `{legacy_plain}`
- `users.role='admin'` -> `sys_users.user_type='platform_admin'`
- `users.role='customer'` -> `sys_users.user_type='enterprise'`
- `users.max_reports` -> kept in remarks and quota snapshot
- generated business key:
  - `user_code = LEGACY_RSU_<old_user_id>`

Reason:

- preserve the original login identifier
- keep the old password value traceable for one-time transition
- make it explicit that the imported value is not a real production hash

### 2. Legacy users -> organizations

The old system has no explicit organization table, so the migration creates two organization layers:

1. requester organization per legacy customer user
2. subject organization per legacy project

Rules:

- customer requester org:
  - `org_code = LEGACY_REQORG_<old_user_id>`
  - `org_name = Legacy Account <username>`
- project subject org:
  - `org_code = LEGACY_SUBORG_PRJ_<old_project_id>`
  - `org_name = project.company_name`
  - `org_short_name = project.project_name`
- legacy admins are attached to the seeded platform org `ORG_PLATFORM`

Reason:

- the new platform separates "who requested the task" from "which enterprise is the report about"
- the old data does not contain a stable enterprise master table
- project-level subject orgs avoid guessing cross-project company deduplication

### 3. Legacy roles -> `sys_user_roles`

Rules:

- old `admin` -> role `platform_sys_admin`
- old `customer` -> role `enterprise_admin`

Reason:

- old customers can create projects, create reports, and generate reports
- this behavior is closer to organization-level business admins than read-only members

### 4. Legacy quota -> `ops_subscriptions`

Rules:

- old admins receive package `pkg_internal_only`
- old customers receive package `pkg_enterprise_service`
- `users.max_reports` is preserved inside `ops_subscriptions.quota_snapshot`
- generated reports are written into `ops_usage_records`

Reason:

- the old system had only a simple per-user report quota
- the new platform uses package and subscription control
- keeping quota in JSON snapshot preserves the old business meaning without blocking later package redesign

### 5. Legacy project/report -> `risk_report_*`

Rules:

- insert one template row:
  - `template_code = legacy_risk_control_v1`
- `project + report` -> one `risk_report_tasks` row per report
- `report_content` -> `risk_report_inputs`
- `report_personnel` -> aggregated JSON input `legacy_personnel_list`
- `report.status` mapping:
  - `draft -> draft`
  - `generated -> completed`
  - `archived -> archived`
- `report.generated_at` -> `risk_report_tasks.completed_at`
- one `risk_report_outputs` row per report

Reason:

- the old system stores report content as editable input fields, not separated AI intermediate output
- therefore the direct target is `risk_report_inputs`
- `risk_report_ai_results` is intentionally left empty in this first migration

### 6. Legacy upload paths -> `sys_files`

Rules:

- any `report_content.field_value` matching `report_<id>/...` is registered in `sys_files`
- `storage_path` points to:
  - `modules/risk_report_system/uploads/<relative_path>`
- helper map table keeps the old relative path and the new `sys_files.id`

Reason:

- the old code stores file paths inline in content values
- the new platform needs a managed file inventory even before full frontend refactoring

## Target Table Matrix

| Source | Target | Rule |
|---|---|---|
| `users` | `sys_users` | direct account migration with legacy password marker |
| `users.role` | `sys_user_roles` | `admin -> platform_sys_admin`, `customer -> enterprise_admin` |
| `users.max_reports` | `ops_subscriptions.quota_snapshot` | preserved as legacy quota |
| `project.owner_id` | `sys_organizations` requester org | one requester org per customer account |
| `project.company_name` | `sys_organizations` subject org | one subject org per project |
| `report` | `risk_report_tasks` | one task per report |
| `report_content` | `risk_report_inputs` | one input row per field |
| `report_personnel` | `risk_report_inputs` | aggregated under `legacy_personnel_list` |
| `report.status` | `risk_report_outputs.review_status` | `generated -> confirmed`, others stay draft |
| file path values | `sys_files` | register local file metadata |

## Helper Mapping Tables

The migration SQL creates these trace tables:

- `mig_risk_system_user_map`
- `mig_risk_system_project_map`
- `mig_risk_system_report_map`
- `mig_risk_system_file_map`

They are part of the migration design, not user-facing business tables.

They let us:

- trace old IDs to new IDs
- rerun migration diagnostics safely
- backfill code changes later without re-guessing mapping rules

## Known Gaps

- old passwords are not production-safe hashes after migration
- old projects do not have clean enterprise master data, so subject orgs are created per project
- old generated Word files were not found in the source project, so `risk_report_outputs.final_file_id` stays empty for now
- `risk_report_ai_results` is not populated because the old system has no explicit AI-result layer

## Next Suggested Step

After running the migration SQL:

1. build a password reset or one-time rehash flow for imported users
2. refactor the risk report module to read from `huagong_platform`
3. optionally merge duplicate subject organizations after manual review
