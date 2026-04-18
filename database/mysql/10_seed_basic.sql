USE huagong_platform;

DELETE FROM ops_package_features;
DELETE FROM ops_usage_records;
DELETE FROM ops_download_auths;
DELETE FROM ops_payments;
DELETE FROM ops_subscriptions;
DELETE FROM ops_orders;
DELETE FROM ops_features;
DELETE FROM ops_packages;

DELETE FROM sys_role_permissions;
DELETE FROM sys_data_permission_rules;
DELETE FROM sys_user_roles;
DELETE FROM sys_permissions;
DELETE FROM sys_menus;
DELETE FROM sys_modules;
DELETE FROM sys_roles;
DELETE FROM sys_user_org_relations;
DELETE FROM sys_organizations;
DELETE FROM sys_users;
DELETE FROM sys_dict_items;

INSERT INTO sys_dict_items (
  dict_type_code, item_code, item_name, item_value, sort_no, status, remark
) VALUES
  ('industry_code', 'chemical', 'Chemical', 'chemical', 10, 'active', 'Industry dictionary'),
  ('industry_code', 'industrial_trade', 'Industrial Trade', 'industrial_trade', 20, 'active', 'Industry dictionary'),
  ('industry_code', 'park', 'Park', 'park', 30, 'active', 'Industry dictionary'),
  ('payment_channel', 'alipay', 'Alipay', 'alipay', 10, 'active', 'Payment channel'),
  ('payment_channel', 'wechat', 'WeChat', 'wechat', 20, 'active', 'Payment channel'),
  ('payment_channel', 'offline', 'Offline', 'offline', 30, 'active', 'Payment channel'),
  ('region_level', 'province', 'Province', 'province', 10, 'active', 'Region level'),
  ('region_level', 'city', 'City', 'city', 20, 'active', 'Region level'),
  ('region_level', 'district', 'District', 'district', 30, 'active', 'Region level');

INSERT INTO sys_users (
  user_code, login_name, password_hash, display_name, real_name, email, mobile,
  user_type, identity_status, account_status, source_channel, remark
) VALUES (
  'U000001',
  'admin',
  '$2b$12$replace_me_with_real_password_hash',
  'Platform Admin',
  'Platform Admin',
  'admin@huagong.local',
  '13800000000',
  'platform_admin',
  'verified',
  'active',
  'system_seed',
  'Initial seeded platform administrator'
);

INSERT INTO sys_organizations (
  org_code, org_name, org_short_name, org_type, parent_org_id, root_org_id, org_level,
  region_code, industry_code, auth_status, service_status, contact_person, contact_mobile,
  contact_email, certification_no, certified_at, sort_no, remark
) VALUES
  (
    'ORG_PLATFORM',
    'Huagong Platform Operator',
    'Platform',
    'platform',
    NULL,
    NULL,
    1,
    'CN',
    'park',
    'verified',
    'active',
    'Platform Admin',
    '13800000000',
    'admin@huagong.local',
    'PLATFORM-SEED',
    CURRENT_TIMESTAMP(3),
    1,
    'Platform root organization'
  ),
  (
    'ORG_INTERNAL_ADMIN',
    'Internal Admin Department',
    'Admin Dept',
    'department',
    NULL,
    NULL,
    2,
    'CN-DEFAULT',
    'park',
    'not_required',
    'active',
    'Platform Admin',
    '13800000000',
    'admin@huagong.local',
    NULL,
    NULL,
    10,
    'Default internal admin department'
  );

UPDATE sys_organizations
SET root_org_id = id
WHERE org_code = 'ORG_PLATFORM';

UPDATE sys_organizations child
JOIN sys_organizations root_org
  ON root_org.org_code = 'ORG_PLATFORM'
SET child.parent_org_id = root_org.id,
    child.root_org_id = root_org.id
WHERE child.org_code = 'ORG_INTERNAL_ADMIN';

INSERT INTO sys_user_org_relations (
  relation_code, user_id, org_id, relation_type, identity_in_org,
  is_primary, is_default_login_org, relation_status, remark
)
SELECT
  'UOR000001',
  u.id,
  o.id,
  'owner',
  'platform_super_admin',
  1,
  1,
  'active',
  'Seeded platform admin relation'
FROM sys_users u
JOIN sys_organizations o ON o.org_code = 'ORG_PLATFORM'
WHERE u.user_code = 'U000001';

INSERT INTO sys_modules (
  module_code, module_name, module_type, route_path, icon_name, sort_no, status, remark
) VALUES
  ('platform_center', 'Platform Center', 'platform', '/platform', 'setting', 10, 'active', 'Platform foundation'),
  ('portrait_center', 'Portrait Center', 'business', '/portrait', 'radar-chart', 20, 'active', 'Safety portrait'),
  ('risk_report_center', 'Risk Report Center', 'report', '/risk-report', 'file-text', 30, 'active', 'AI risk reports'),
  ('contract_center', 'Contract Center', 'business', '/contract-review', 'profile', 40, 'active', 'Contract review'),
  ('inspect_center', 'Inspect Center', 'business', '/inspect', 'audit', 50, 'active', 'Inspection and analysis'),
  ('learn_center', 'Learning Center', 'tool', '/micro-classroom', 'book', 60, 'active', 'Micro classroom'),
  ('ops_center', 'Operations Center', 'operation', '/ops', 'wallet', 70, 'active', 'Packages and billing'),
  ('admin_center', 'Admin Center', 'platform', '/admin', 'safety', 80, 'active', 'System admin'),
  ('training_agent_matrix_center', 'Training Agent Matrix', 'tool', '/training-agent-matrix', 'appstore', 90, 'active', 'Training agents');

INSERT INTO sys_menus (
  menu_code, module_id, parent_menu_id, menu_name, menu_type, route_path,
  component_path, permission_key, visible_flag, keep_alive_flag, external_flag, sort_no, status
)
SELECT 'MENU_PLATFORM_ROOT', id, NULL, 'Platform Center', 'menu', '/platform', 'layout/platform/index', 'platform:view', 1, 1, 0, 10, 'active'
FROM sys_modules WHERE module_code = 'platform_center'
UNION ALL
SELECT 'MENU_PORTRAIT_ROOT', id, NULL, 'Portrait Center', 'menu', '/portrait', 'layout/portrait/index', 'portrait:view', 1, 1, 0, 20, 'active'
FROM sys_modules WHERE module_code = 'portrait_center'
UNION ALL
SELECT 'MENU_RISK_ROOT', id, NULL, 'Risk Report Center', 'menu', '/risk-report', 'layout/risk-report/index', 'risk_report:view', 1, 1, 0, 30, 'active'
FROM sys_modules WHERE module_code = 'risk_report_center'
UNION ALL
SELECT 'MENU_CONTRACT_ROOT', id, NULL, 'Contract Center', 'menu', '/contract-review', 'layout/contract/index', 'contract:view', 1, 1, 0, 40, 'active'
FROM sys_modules WHERE module_code = 'contract_center'
UNION ALL
SELECT 'MENU_INSPECT_ROOT', id, NULL, 'Inspect Center', 'menu', '/inspect', 'layout/inspect/index', 'inspect:view', 1, 1, 0, 50, 'active'
FROM sys_modules WHERE module_code = 'inspect_center'
UNION ALL
SELECT 'MENU_LEARN_ROOT', id, NULL, 'Learning Center', 'menu', '/micro-classroom', 'layout/learn/index', 'learn:view', 1, 1, 0, 60, 'active'
FROM sys_modules WHERE module_code = 'learn_center'
UNION ALL
SELECT 'MENU_OPS_ROOT', id, NULL, 'Operations Center', 'menu', '/ops', 'layout/ops/index', 'ops:view', 1, 1, 0, 70, 'active'
FROM sys_modules WHERE module_code = 'ops_center'
UNION ALL
SELECT 'MENU_ADMIN_ROOT', id, NULL, 'Admin Center', 'menu', '/admin', 'layout/admin/index', 'admin:view', 1, 1, 0, 80, 'active'
FROM sys_modules WHERE module_code = 'admin_center'
UNION ALL
SELECT 'MENU_TRAINING_AGENT_ROOT', id, NULL, 'Training Agent Matrix', 'menu', '/training-agent-matrix', 'layout/training-agent/index', 'training_agent:view', 1, 1, 0, 90, 'active'
FROM sys_modules WHERE module_code = 'training_agent_matrix_center';

INSERT INTO sys_roles (
  role_code, role_name, role_scope, role_type, data_scope_type,
  is_system_builtin, status, sort_no, remark
) VALUES
  ('platform_super_admin', 'Platform Super Admin', 'global', 'platform_admin', 'all', 1, 'active', 10, 'All platform permissions'),
  ('platform_sys_admin', 'Platform System Admin', 'global', 'platform_admin', 'all', 1, 'active', 20, 'Platform maintenance'),
  ('enterprise_admin', 'Enterprise Admin', 'organization', 'enterprise', 'organization', 1, 'active', 100, 'Enterprise manager'),
  ('enterprise_member', 'Enterprise Member', 'organization', 'enterprise', 'organization', 1, 'active', 110, 'Enterprise member'),
  ('government_regulator', 'Government Regulator', 'organization', 'government', 'jurisdiction', 1, 'active', 120, 'Government regulator');

INSERT INTO sys_permissions (
  permission_code, module_id, menu_id, permission_name, permission_type,
  action_key, resource_key, status, remark
)
SELECT 'perm.platform.view', m.id, mn.id, 'View Platform Center', 'menu', 'view', 'platform', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_PLATFORM_ROOT' WHERE m.module_code = 'platform_center'
UNION ALL
SELECT 'perm.platform.manage', m.id, mn.id, 'Manage Platform Center', 'button', 'manage', 'platform', 'active', 'Module management'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_PLATFORM_ROOT' WHERE m.module_code = 'platform_center'
UNION ALL
SELECT 'perm.portrait.view', m.id, mn.id, 'View Portrait Center', 'menu', 'view', 'portrait', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_PORTRAIT_ROOT' WHERE m.module_code = 'portrait_center'
UNION ALL
SELECT 'perm.portrait.run', m.id, mn.id, 'Run Portrait', 'button', 'run', 'portrait', 'active', 'Run portrait tasks'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_PORTRAIT_ROOT' WHERE m.module_code = 'portrait_center'
UNION ALL
SELECT 'perm.portrait.download', m.id, mn.id, 'Download Portrait', 'button', 'download', 'portrait', 'active', 'Download portrait outputs'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_PORTRAIT_ROOT' WHERE m.module_code = 'portrait_center'
UNION ALL
SELECT 'perm.risk_report.view', m.id, mn.id, 'View Risk Report Center', 'menu', 'view', 'risk_report', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_RISK_ROOT' WHERE m.module_code = 'risk_report_center'
UNION ALL
SELECT 'perm.risk_report.generate', m.id, mn.id, 'Generate Risk Report', 'button', 'generate', 'risk_report', 'active', 'Generate reports'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_RISK_ROOT' WHERE m.module_code = 'risk_report_center'
UNION ALL
SELECT 'perm.risk_report.export', m.id, mn.id, 'Export Risk Report', 'button', 'export', 'risk_report', 'active', 'Export reports'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_RISK_ROOT' WHERE m.module_code = 'risk_report_center'
UNION ALL
SELECT 'perm.contract.view', m.id, mn.id, 'View Contract Center', 'menu', 'view', 'contract', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_CONTRACT_ROOT' WHERE m.module_code = 'contract_center'
UNION ALL
SELECT 'perm.inspect.view', m.id, mn.id, 'View Inspect Center', 'menu', 'view', 'inspect', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_INSPECT_ROOT' WHERE m.module_code = 'inspect_center'
UNION ALL
SELECT 'perm.learn.view', m.id, mn.id, 'View Learning Center', 'menu', 'view', 'learn', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_LEARN_ROOT' WHERE m.module_code = 'learn_center'
UNION ALL
SELECT 'perm.ops.view', m.id, mn.id, 'View Operations Center', 'menu', 'view', 'ops', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_OPS_ROOT' WHERE m.module_code = 'ops_center'
UNION ALL
SELECT 'perm.admin.view', m.id, mn.id, 'View Admin Center', 'menu', 'view', 'admin', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_ADMIN_ROOT' WHERE m.module_code = 'admin_center'
UNION ALL
SELECT 'perm.training_agent.view', m.id, mn.id, 'View Training Agent Matrix', 'menu', 'view', 'training_agent', 'active', 'Module access'
FROM sys_modules m JOIN sys_menus mn ON mn.menu_code = 'MENU_TRAINING_AGENT_ROOT' WHERE m.module_code = 'training_agent_matrix_center';

INSERT INTO sys_role_permissions (role_id, permission_id, grant_scope, created_by)
SELECT r.id, p.id, 'allow', 1
FROM sys_roles r
JOIN sys_permissions p
WHERE r.role_code = 'platform_super_admin';

INSERT INTO sys_role_permissions (role_id, permission_id, grant_scope, created_by)
SELECT r.id, p.id, 'allow', 1
FROM sys_roles r
JOIN sys_permissions p
WHERE r.role_code = 'platform_sys_admin'
  AND p.permission_code IN (
    'perm.platform.view',
    'perm.platform.manage',
    'perm.admin.view',
    'perm.ops.view',
    'perm.portrait.view',
    'perm.risk_report.view',
    'perm.learn.view'
  );

INSERT INTO sys_role_permissions (role_id, permission_id, grant_scope, created_by)
SELECT r.id, p.id, 'allow', 1
FROM sys_roles r
JOIN sys_permissions p
WHERE r.role_code = 'enterprise_admin'
  AND p.permission_code IN (
    'perm.portrait.view',
    'perm.portrait.run',
    'perm.portrait.download',
    'perm.risk_report.view',
    'perm.risk_report.generate',
    'perm.risk_report.export',
    'perm.learn.view'
  );

INSERT INTO sys_role_permissions (role_id, permission_id, grant_scope, created_by)
SELECT r.id, p.id, 'allow', 1
FROM sys_roles r
JOIN sys_permissions p
WHERE r.role_code = 'enterprise_member'
  AND p.permission_code IN (
    'perm.portrait.view',
    'perm.risk_report.view',
    'perm.learn.view'
  );

INSERT INTO sys_role_permissions (role_id, permission_id, grant_scope, created_by)
SELECT r.id, p.id, 'allow', 1
FROM sys_roles r
JOIN sys_permissions p
WHERE r.role_code = 'government_regulator'
  AND p.permission_code IN (
    'perm.portrait.view',
    'perm.portrait.download',
    'perm.risk_report.view',
    'perm.learn.view'
  );

INSERT INTO sys_user_roles (
  user_id, org_id, role_id, source_type, assignment_status, effective_from, created_by
)
SELECT
  u.id,
  o.id,
  r.id,
  'system',
  'active',
  CURRENT_TIMESTAMP(3),
  1
FROM sys_users u
JOIN sys_organizations o ON o.org_code = 'ORG_PLATFORM'
JOIN sys_roles r ON r.role_code = 'platform_super_admin'
WHERE u.user_code = 'U000001';

INSERT INTO sys_data_permission_rules (
  rule_code, rule_name, role_id, org_id, module_code, object_type, scope_type,
  custom_expression, priority_no, status, remark, created_by
)
SELECT
  'DPR_ENTERPRISE_ADMIN',
  'Enterprise admin organization scope',
  r.id,
  NULL,
  'risk_report_center',
  'risk_report_task',
  'organization',
  NULL,
  100,
  'active',
  'Enterprise admin can access organization data',
  1
FROM sys_roles r
WHERE r.role_code = 'enterprise_admin';

INSERT INTO ops_packages (
  package_code, package_name, package_level, target_type, billing_type,
  duration_days, member_limit, ai_quota, report_download_quota, price_amount,
  currency_code, status, sort_no, remark
) VALUES
  ('pkg_personal_free', 'Personal Free', 1, 'personal', 'free', 3650, 1, 5, 0, 0.00, 'CNY', 'active', 10, 'Free trial package'),
  ('pkg_enterprise_service', 'Enterprise Service', 10, 'enterprise', 'subscription', 365, 50, 2000, 500, 19999.00, 'CNY', 'active', 50, 'Enterprise service package'),
  ('pkg_government_full', 'Government Full', 20, 'government', 'subscription', 365, 100, 5000, 1000, 59999.00, 'CNY', 'active', 60, 'Government package'),
  ('pkg_internal_only', 'Internal Only', 99, 'internal', 'free', 3650, 500, 999999, 999999, 0.00, 'CNY', 'active', 70, 'Internal package');

INSERT INTO ops_features (
  feature_code, feature_name, module_code, feature_type, unit_type, default_quota, status, remark
) VALUES
  ('feat_portrait_access', 'Portrait Access', 'portrait_center', 'module_access', 'switch', 1, 'active', 'Portrait module access'),
  ('feat_portrait_run', 'Portrait Run', 'portrait_center', 'ai_usage', 'count', 0, 'active', 'Portrait task execution'),
  ('feat_portrait_download', 'Portrait Download', 'portrait_center', 'download', 'count', 0, 'active', 'Portrait download'),
  ('feat_risk_report_access', 'Risk Report Access', 'risk_report_center', 'module_access', 'switch', 1, 'active', 'Risk report module access'),
  ('feat_risk_report_generate', 'Risk Report Generate', 'risk_report_center', 'ai_usage', 'count', 0, 'active', 'Risk report generation'),
  ('feat_risk_report_export', 'Risk Report Export', 'risk_report_center', 'download', 'count', 0, 'active', 'Risk report export'),
  ('feat_learn_access', 'Learn Access', 'learn_center', 'module_access', 'switch', 1, 'active', 'Learning center access'),
  ('feat_ops_access', 'Ops Access', 'ops_center', 'module_access', 'switch', 1, 'active', 'Operations center access'),
  ('feat_admin_access', 'Admin Access', 'admin_center', 'module_access', 'switch', 1, 'active', 'Admin access'),
  ('feat_enterprise_member_limit', 'Enterprise Member Limit', 'ops_center', 'member_limit', 'user', 0, 'active', 'Enterprise member limit');

INSERT INTO ops_package_features (package_id, feature_id, enabled_flag, quota_value, created_by)
SELECT p.id, f.id, 1, NULL, 1
FROM ops_packages p
JOIN ops_features f
WHERE p.package_code = 'pkg_personal_free'
  AND f.feature_code IN ('feat_learn_access');

INSERT INTO ops_package_features (package_id, feature_id, enabled_flag, quota_value, created_by)
SELECT
  p.id,
  f.id,
  1,
  CASE
    WHEN f.feature_code = 'feat_enterprise_member_limit' THEN 50
    WHEN f.feature_code = 'feat_portrait_run' THEN 500
    WHEN f.feature_code = 'feat_portrait_download' THEN 500
    WHEN f.feature_code = 'feat_risk_report_generate' THEN 1000
    WHEN f.feature_code = 'feat_risk_report_export' THEN 500
    ELSE NULL
  END,
  1
FROM ops_packages p
JOIN ops_features f
WHERE p.package_code = 'pkg_enterprise_service'
  AND f.feature_code IN (
    'feat_portrait_access',
    'feat_portrait_run',
    'feat_portrait_download',
    'feat_risk_report_access',
    'feat_risk_report_generate',
    'feat_risk_report_export',
    'feat_learn_access',
    'feat_enterprise_member_limit'
  );

INSERT INTO ops_package_features (package_id, feature_id, enabled_flag, quota_value, created_by)
SELECT
  p.id,
  f.id,
  1,
  CASE
    WHEN f.feature_code = 'feat_portrait_download' THEN 1000
    WHEN f.feature_code = 'feat_risk_report_generate' THEN 2000
    WHEN f.feature_code = 'feat_risk_report_export' THEN 1000
    ELSE NULL
  END,
  1
FROM ops_packages p
JOIN ops_features f
WHERE p.package_code = 'pkg_government_full'
  AND f.feature_code IN (
    'feat_portrait_access',
    'feat_portrait_download',
    'feat_risk_report_access',
    'feat_risk_report_generate',
    'feat_risk_report_export',
    'feat_learn_access'
  );

INSERT INTO ops_package_features (package_id, feature_id, enabled_flag, quota_value, created_by)
SELECT
  p.id,
  f.id,
  1,
  CASE
    WHEN f.feature_code = 'feat_enterprise_member_limit' THEN 500
    WHEN f.feature_code IN ('feat_portrait_run', 'feat_portrait_download', 'feat_risk_report_generate', 'feat_risk_report_export') THEN 999999
    ELSE NULL
  END,
  1
FROM ops_packages p
JOIN ops_features f
WHERE p.package_code = 'pkg_internal_only'
  AND f.feature_code IN (
    'feat_portrait_access',
    'feat_portrait_run',
    'feat_portrait_download',
    'feat_risk_report_access',
    'feat_risk_report_generate',
    'feat_risk_report_export',
    'feat_learn_access',
    'feat_ops_access',
    'feat_admin_access',
    'feat_enterprise_member_limit'
  );
