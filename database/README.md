# Database Workspace

This folder stores all database artifacts for the project.

Current scope:

- extracted table list from the project plan
- schema strategy notes
- MySQL 8.0 DDL files
- finalized initial account matrix for the 2026-04-08 seed set

Current assumption:

- primary runtime database: MySQL 8.0
- storage engine: InnoDB
- charset: utf8mb4
- soft delete is enabled on core business tables
- V1 uses logical foreign keys plus indexed relation columns

File layout:

- `plan_database_tables.md`: table list extracted from the Word project plan
- `schema_strategy.md`: naming, layering, and modeling rules
- `mysql/00_init.sql`: database bootstrap
- `mysql/01_sys_foundation.sql`: users, organizations, roles, menus, permissions
- `mysql/02_sys_support.sql`: files, messages, dictionaries, logs
- `mysql/03_ops.sql`: packages, subscriptions, orders, payments, download auth
- `mysql/04_portrait.sql`: safety portrait domain
- `mysql/05_risk_report.sql`: intelligent report domain
- `mysql/06_contract.sql`: contract domain
- `mysql/07_inspect.sql`: inspection report domain
- `mysql/08_learn.sql`: learning and resource domain
- `mysql/10_seed_basic.sql`: base seed data for modules, roles, permissions, packages, and admin bootstrap
- `mysql/11_migrate_risk_system.sql`: legacy `risk_system` to `huagong_platform` migration
- `mysql/12_legacy_risk_runtime_compat.sql`: compatibility tables so the legacy risk report Flask module can run on `huagong_platform`
- `mysql/13_seed_test_accounts.sql`: finalized 21-account initialization seed, including role completion, account matrix, and default subscriptions
- `mysql/99_all.sql`: one-shot execution entry, currently including `13_seed_test_accounts.sql`
- `risk_system_mapping.md`: legacy risk report database mapping notes
- `role_account_plan_20260408.md`: finalized role-to-account mapping
- `test_accounts_20260408.md`: plain-text account matrix with current passwords

Notes:

- These SQL files are saved inside the project folder as requested.
- The actual runtime database files on a server will usually live in the database service data directory, not in this repo folder.
- `99_all.sql` now imports the finalized account seed so a fresh bootstrap lands the current 21-account matrix directly.
- The legacy migration script is not included in `99_all.sql` because it depends on an external source database named `risk_system`.
- The compatibility script is transitional. It keeps the old risk report module functional while the route/service layer is refactored to the new schema.
