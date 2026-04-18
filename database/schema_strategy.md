# Schema Strategy

## 1. Layering

The schema follows the project plan:

- master data layer: users, organizations, roles, menus, permissions, packages, features
- business data layer: portrait, risk report, contract, inspection, learning
- analysis layer: not implemented in this first SQL batch

## 2. Naming

Rules:

- table names use lowercase snake case
- platform tables use `sys_`
- operations and billing tables use `ops_`
- portrait tables use `portrait_`
- intelligent report tables use `risk_report_`
- contract tables use `contract_`
- inspection tables use `inspect_`
- learning tables use `learn_`

## 3. Common Columns

Most core tables follow this shape:

- numeric surrogate primary key: `id`
- stable business code: `*_code`
- status field
- version field when object snapshots matter
- `created_by`, `created_at`, `updated_by`, `updated_at`
- `deleted_flag`, `deleted_at`
- `owner_org_id` or equivalent where organization isolation matters

## 4. Permission Model

The platform does not rely on roles only.

The effective access path is:

1. package or service subscription
2. user organization relationship
3. user role in that organization
4. function permission
5. data scope rule

That is why the schema includes:

- `sys_user_org_relations`
- `sys_user_roles`
- `sys_role_permissions`
- `sys_data_permission_rules`
- `ops_subscriptions`
- `ops_download_auths`

## 5. AI and Workflow Model

All AI-enabled domains follow the same pattern:

- source object table
- AI task table
- AI result table
- output or snapshot table when needed

This keeps:

- raw business data separate from AI output
- AI output separate from human confirmation
- workflow and model version traceable

## 6. Foreign Key Policy

V1 does not use broad physical foreign key constraints across the whole platform.

Reason:

- staged initialization is simpler
- soft delete is easier to operate
- cross-domain migration is less fragile
- bootstrapping admin users and base dictionaries is easier

Instead, V1 enforces integrity by:

- business codes
- indexed relation columns
- application service checks
- audit logs

If needed, we can add physical foreign keys later on a per-domain basis.
