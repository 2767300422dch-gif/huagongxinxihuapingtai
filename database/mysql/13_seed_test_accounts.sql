USE huagong_platform;

SET NAMES utf8mb4;

INSERT INTO sys_roles (
  role_code, role_name, role_scope, role_type, data_scope_type,
  is_system_builtin, status, sort_no, remark
) VALUES
  ('platform_super_admin', 'Platform Super Admin', 'global', 'platform_admin', 'all', 1, 'active', 10, 'All platform permissions'),
  ('platform_sys_admin', 'Platform System Admin', 'global', 'platform_admin', 'all', 1, 'active', 20, 'Platform maintenance'),
  ('platform_ops_admin', 'Platform Operations Admin', 'global', 'platform_admin', 'all', 1, 'active', 30, 'Platform operations and account delivery'),
  ('permission_admin', 'Permission Admin', 'global', 'platform_admin', 'all', 1, 'active', 40, 'Permission, role, and organization maintenance'),
  ('audit_admin', 'Audit Admin', 'global', 'platform_admin', 'all', 1, 'active', 50, 'Audit and operation tracking'),
  ('external_personal_user', 'External Personal User', 'organization', 'external', 'self', 1, 'active', 90, 'External personal access account'),
  ('enterprise_admin', 'Enterprise Admin', 'organization', 'enterprise', 'organization', 1, 'active', 100, 'Enterprise manager'),
  ('enterprise_member', 'Enterprise Member', 'organization', 'enterprise', 'organization', 1, 'active', 110, 'Enterprise member'),
  ('government_regulator', 'Government Regulator', 'organization', 'government', 'jurisdiction', 1, 'active', 120, 'Government regulator'),
  ('government_analyst', 'Government Analyst', 'organization', 'government', 'jurisdiction', 1, 'active', 130, 'Government analyst'),
  ('company_executive', 'Company Executive', 'department', 'internal', 'organization', 1, 'active', 200, 'Internal executive user'),
  ('project_manager', 'Project Manager', 'department', 'internal', 'department', 1, 'active', 210, 'Project manager'),
  ('administrative_staff', 'Administrative Staff', 'department', 'internal', 'department', 1, 'active', 220, 'Administrative staff'),
  ('financial_staff', 'Financial Staff', 'department', 'internal', 'department', 1, 'active', 230, 'Financial staff'),
  ('inspection_teacher', 'Inspection Teacher', 'department', 'internal', 'department', 1, 'active', 240, 'Inspection teacher'),
  ('intern_staff', 'Intern Staff', 'department', 'internal', 'self', 1, 'active', 250, 'Intern support account')
ON DUPLICATE KEY UPDATE
  role_name = VALUES(role_name),
  role_scope = VALUES(role_scope),
  role_type = VALUES(role_type),
  data_scope_type = VALUES(data_scope_type),
  is_system_builtin = VALUES(is_system_builtin),
  status = VALUES(status),
  sort_no = VALUES(sort_no),
  remark = VALUES(remark);

INSERT IGNORE INTO sys_role_permissions (role_id, permission_id, grant_scope, created_by)
SELECT r.id, p.id, 'allow', 1
FROM (
  SELECT 'platform_sys_admin' AS role_code, 'perm.platform.view' AS permission_code
  UNION ALL SELECT 'platform_sys_admin', 'perm.platform.manage'
  UNION ALL SELECT 'platform_sys_admin', 'perm.admin.view'
  UNION ALL SELECT 'platform_sys_admin', 'perm.ops.view'
  UNION ALL SELECT 'platform_sys_admin', 'perm.portrait.view'
  UNION ALL SELECT 'platform_sys_admin', 'perm.portrait.run'
  UNION ALL SELECT 'platform_sys_admin', 'perm.portrait.download'
  UNION ALL SELECT 'platform_sys_admin', 'perm.risk_report.view'
  UNION ALL SELECT 'platform_sys_admin', 'perm.risk_report.generate'
  UNION ALL SELECT 'platform_sys_admin', 'perm.risk_report.export'
  UNION ALL SELECT 'platform_sys_admin', 'perm.contract.view'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.view'
  UNION ALL SELECT 'platform_sys_admin', 'perm.learn.view'
  UNION ALL SELECT 'platform_sys_admin', 'perm.training_agent.view'
  UNION ALL SELECT 'platform_ops_admin', 'perm.platform.view'
  UNION ALL SELECT 'platform_ops_admin', 'perm.admin.view'
  UNION ALL SELECT 'platform_ops_admin', 'perm.ops.view'
  UNION ALL SELECT 'platform_ops_admin', 'perm.portrait.view'
  UNION ALL SELECT 'platform_ops_admin', 'perm.risk_report.view'
  UNION ALL SELECT 'platform_ops_admin', 'perm.risk_report.export'
  UNION ALL SELECT 'platform_ops_admin', 'perm.contract.view'
  UNION ALL SELECT 'platform_ops_admin', 'perm.learn.view'
  UNION ALL SELECT 'platform_ops_admin', 'perm.training_agent.view'
  UNION ALL SELECT 'permission_admin', 'perm.platform.view'
  UNION ALL SELECT 'permission_admin', 'perm.platform.manage'
  UNION ALL SELECT 'permission_admin', 'perm.admin.view'
  UNION ALL SELECT 'permission_admin', 'perm.learn.view'
  UNION ALL SELECT 'permission_admin', 'perm.training_agent.view'
  UNION ALL SELECT 'audit_admin', 'perm.platform.view'
  UNION ALL SELECT 'audit_admin', 'perm.admin.view'
  UNION ALL SELECT 'audit_admin', 'perm.ops.view'
  UNION ALL SELECT 'audit_admin', 'perm.portrait.view'
  UNION ALL SELECT 'audit_admin', 'perm.portrait.download'
  UNION ALL SELECT 'audit_admin', 'perm.risk_report.view'
  UNION ALL SELECT 'audit_admin', 'perm.risk_report.export'
  UNION ALL SELECT 'audit_admin', 'perm.contract.view'
  UNION ALL SELECT 'audit_admin', 'perm.inspect.view'
  UNION ALL SELECT 'audit_admin', 'perm.learn.view'
  UNION ALL SELECT 'external_personal_user', 'perm.learn.view'
  UNION ALL SELECT 'external_personal_user', 'perm.training_agent.view'
  UNION ALL SELECT 'enterprise_admin', 'perm.portrait.view'
  UNION ALL SELECT 'enterprise_admin', 'perm.portrait.run'
  UNION ALL SELECT 'enterprise_admin', 'perm.portrait.download'
  UNION ALL SELECT 'enterprise_admin', 'perm.risk_report.view'
  UNION ALL SELECT 'enterprise_admin', 'perm.risk_report.generate'
  UNION ALL SELECT 'enterprise_admin', 'perm.risk_report.export'
  UNION ALL SELECT 'enterprise_admin', 'perm.contract.view'
  UNION ALL SELECT 'enterprise_admin', 'perm.learn.view'
  UNION ALL SELECT 'enterprise_member', 'perm.portrait.view'
  UNION ALL SELECT 'enterprise_member', 'perm.risk_report.view'
  UNION ALL SELECT 'enterprise_member', 'perm.learn.view'
  UNION ALL SELECT 'government_regulator', 'perm.portrait.view'
  UNION ALL SELECT 'government_regulator', 'perm.portrait.download'
  UNION ALL SELECT 'government_regulator', 'perm.risk_report.view'
  UNION ALL SELECT 'government_regulator', 'perm.risk_report.export'
  UNION ALL SELECT 'government_regulator', 'perm.learn.view'
  UNION ALL SELECT 'government_analyst', 'perm.portrait.view'
  UNION ALL SELECT 'government_analyst', 'perm.portrait.download'
  UNION ALL SELECT 'government_analyst', 'perm.risk_report.view'
  UNION ALL SELECT 'government_analyst', 'perm.risk_report.export'
  UNION ALL SELECT 'government_analyst', 'perm.inspect.view'
  UNION ALL SELECT 'government_analyst', 'perm.learn.view'
  UNION ALL SELECT 'company_executive', 'perm.portrait.view'
  UNION ALL SELECT 'company_executive', 'perm.portrait.download'
  UNION ALL SELECT 'company_executive', 'perm.risk_report.view'
  UNION ALL SELECT 'company_executive', 'perm.risk_report.export'
  UNION ALL SELECT 'company_executive', 'perm.contract.view'
  UNION ALL SELECT 'company_executive', 'perm.inspect.view'
  UNION ALL SELECT 'company_executive', 'perm.learn.view'
  UNION ALL SELECT 'company_executive', 'perm.training_agent.view'
  UNION ALL SELECT 'project_manager', 'perm.portrait.view'
  UNION ALL SELECT 'project_manager', 'perm.portrait.run'
  UNION ALL SELECT 'project_manager', 'perm.portrait.download'
  UNION ALL SELECT 'project_manager', 'perm.risk_report.view'
  UNION ALL SELECT 'project_manager', 'perm.risk_report.generate'
  UNION ALL SELECT 'project_manager', 'perm.risk_report.export'
  UNION ALL SELECT 'project_manager', 'perm.contract.view'
  UNION ALL SELECT 'project_manager', 'perm.inspect.view'
  UNION ALL SELECT 'project_manager', 'perm.learn.view'
  UNION ALL SELECT 'administrative_staff', 'perm.contract.view'
  UNION ALL SELECT 'administrative_staff', 'perm.risk_report.view'
  UNION ALL SELECT 'administrative_staff', 'perm.learn.view'
  UNION ALL SELECT 'financial_staff', 'perm.ops.view'
  UNION ALL SELECT 'financial_staff', 'perm.contract.view'
  UNION ALL SELECT 'financial_staff', 'perm.risk_report.view'
  UNION ALL SELECT 'financial_staff', 'perm.learn.view'
  UNION ALL SELECT 'inspection_teacher', 'perm.inspect.view'
  UNION ALL SELECT 'inspection_teacher', 'perm.portrait.view'
  UNION ALL SELECT 'inspection_teacher', 'perm.risk_report.view'
  UNION ALL SELECT 'inspection_teacher', 'perm.learn.view'
  UNION ALL SELECT 'intern_staff', 'perm.learn.view'
  UNION ALL SELECT 'intern_staff', 'perm.training_agent.view'
) seed
JOIN sys_roles r
  ON r.role_code = seed.role_code
JOIN sys_permissions p
  ON p.permission_code = seed.permission_code;

DELETE ur
FROM sys_user_roles ur
JOIN sys_users u
  ON u.id = ur.user_id
WHERE u.user_code LIKE 'TESTU_20260408_%';

DELETE rel
FROM sys_user_org_relations rel
JOIN sys_users u
  ON u.id = rel.user_id
WHERE u.user_code LIKE 'TESTU_20260408_%';

INSERT INTO sys_organizations (
  org_code, org_name, org_short_name, org_type, parent_org_id, root_org_id, org_level,
  region_code, industry_code, auth_status, service_status, contact_person, contact_mobile,
  contact_email, certification_no, certified_at, sort_no, remark, created_by, updated_by
)
SELECT
  'ORG_TEST_PLATFORM_CENTER', '华工平台运营中心', '平台运营中心', 'department',
  p.id, p.id, 2,
  'CN-SH', 'park', 'not_required', 'active', 'Dch', '12345678910',
  'seed20260408_01@huagong.test', NULL, NULL, 210, '2026-04-08 账号矩阵组织', 1, 1
FROM sys_organizations p
WHERE p.org_code = 'ORG_PLATFORM'
ON DUPLICATE KEY UPDATE
  org_name = VALUES(org_name),
  org_short_name = VALUES(org_short_name),
  parent_org_id = VALUES(parent_org_id),
  root_org_id = VALUES(root_org_id),
  contact_person = VALUES(contact_person),
  contact_mobile = VALUES(contact_mobile),
  contact_email = VALUES(contact_email),
  updated_by = VALUES(updated_by);

INSERT INTO sys_organizations (
  org_code, org_name, org_short_name, org_type, parent_org_id, root_org_id, org_level,
  region_code, industry_code, auth_status, service_status, contact_person, contact_mobile,
  contact_email, certification_no, certified_at, sort_no, remark, created_by, updated_by
)
SELECT
  'ORG_TEST_INTERNAL_TEAM', '华工内部项目组', '内部项目组', 'department',
  p.id, p.id, 2,
  'CN-SH', 'park', 'not_required', 'active', '王鸣浩', '15320861023',
  'seed20260408_16@huagong.test', NULL, NULL, 220, '2026-04-08 账号矩阵组织', 1, 1
FROM sys_organizations p
WHERE p.org_code = 'ORG_PLATFORM'
ON DUPLICATE KEY UPDATE
  org_name = VALUES(org_name),
  org_short_name = VALUES(org_short_name),
  parent_org_id = VALUES(parent_org_id),
  root_org_id = VALUES(root_org_id),
  contact_person = VALUES(contact_person),
  contact_mobile = VALUES(contact_mobile),
  contact_email = VALUES(contact_email),
  updated_by = VALUES(updated_by);

INSERT INTO sys_organizations (
  org_code, org_name, org_short_name, org_type, parent_org_id, root_org_id, org_level,
  region_code, industry_code, auth_status, service_status, contact_person, contact_mobile,
  contact_email, certification_no, certified_at, sort_no, remark, created_by, updated_by
)
SELECT
  'ORG_TEST_EXTERNAL_USERS', '外部个人用户池', '外部用户池', 'department',
  p.id, p.id, 2,
  'CN-SH', 'park', 'not_required', 'active', 'Xxx4', '15320861014',
  'seed20260408_07@huagong.test', NULL, NULL, 230, '2026-04-08 账号矩阵组织', 1, 1
FROM sys_organizations p
WHERE p.org_code = 'ORG_PLATFORM'
ON DUPLICATE KEY UPDATE
  org_name = VALUES(org_name),
  org_short_name = VALUES(org_short_name),
  parent_org_id = VALUES(parent_org_id),
  root_org_id = VALUES(root_org_id),
  contact_person = VALUES(contact_person),
  contact_mobile = VALUES(contact_mobile),
  contact_email = VALUES(contact_email),
  updated_by = VALUES(updated_by);

INSERT INTO sys_organizations (
  org_code, org_name, org_short_name, org_type, parent_org_id, root_org_id, org_level,
  region_code, industry_code, auth_status, service_status, contact_person, contact_mobile,
  contact_email, certification_no, certified_at, sort_no, remark, created_by, updated_by
) VALUES
  (
    'ORG_TEST_ENTERPRISE_HUAGONG',
    '华工演示企业',
    '华工演示',
    'enterprise',
    NULL,
    NULL,
    1,
    'CN-SH',
    'chemical',
    'verified',
    'active',
    'Xxx5',
    '15320861015',
    'seed20260408_08@huagong.test',
    'TEST-ENT-HG-20260408',
    CURRENT_TIMESTAMP(3),
    310,
    '2026-04-08 账号矩阵组织',
    1,
    1
  ),
  (
    'ORG_TEST_GOV_SONGJIANG',
    '松江监管部门',
    '松江监管',
    'government',
    NULL,
    NULL,
    1,
    'CN-SH-SJ',
    'park',
    'verified',
    'active',
    'Xxx8',
    '15320861018',
    'seed20260408_11@huagong.test',
    'TEST-GOV-SJ-20260408',
    CURRENT_TIMESTAMP(3),
    320,
    '2026-04-08 账号矩阵组织',
    1,
    1
  )
ON DUPLICATE KEY UPDATE
  org_name = VALUES(org_name),
  org_short_name = VALUES(org_short_name),
  contact_person = VALUES(contact_person),
  contact_mobile = VALUES(contact_mobile),
  contact_email = VALUES(contact_email),
  certification_no = VALUES(certification_no),
  updated_by = VALUES(updated_by);

UPDATE sys_organizations
SET root_org_id = id
WHERE org_code IN (
  'ORG_TEST_ENTERPRISE_HUAGONG',
  'ORG_TEST_GOV_SONGJIANG'
);

INSERT INTO sys_users (
  user_code, login_name, password_hash, display_name, real_name, email, mobile,
  user_type, identity_status, account_status, source_channel, remark, created_by, updated_by
) VALUES
  ('TESTU_20260408_01', '12345678910', '$2b$12$bv6gpBIE7YgtvHAKopVGc.c58vXZpDGjt43xMDvVfoATNFYVwXTlu', 'Dch', 'Dch', 'seed20260408_01@huagong.test', '12345678910', 'platform_admin', 'verified', 'active', 'test_seed_final', '平台超级管理员定稿账号', 1, 1),
  ('TESTU_20260408_02', '15317676908', '$2b$12$ewJoAn3GuDpH9/AvncmzSuMg014E8fIB.6ITvsLWkkhsoUoWxecla', '叶国斌', '叶国斌', 'seed20260408_02@huagong.test', '15317676908', 'platform_admin', 'verified', 'active', 'test_seed_final', '平台系统管理员定稿账号', 1, 1),
  ('TESTU_20260408_03', '15169160920', '$2b$12$Ri7MhyqNRGVTuDj6KLeH0.bvHWA.QcWLQLeHEdo6dwmzUiia/UtmW', '杜崇瀚', '杜崇瀚', 'seed20260408_03@huagong.test', '15169160920', 'platform_admin', 'verified', 'active', 'test_seed_final', '平台系统管理员定稿账号', 1, 1),
  ('TESTU_20260408_04', '15320861011', '$2b$12$k/BnhNTqoyNo6oDhOV9F4ukYYXLq2ipUX2dbulVW40XVN8wq..C9a', 'Xxx1', 'Xxx1', 'seed20260408_04@huagong.test', '15320861011', 'platform_admin', 'verified', 'active', 'test_seed_final', '平台运营管理员定稿账号', 1, 1),
  ('TESTU_20260408_05', '15320861012', '$2b$12$hIVbd0sFr81iu0Ek/Gu9BuH5Sa2fZhyH4Mvg08G0wSCGW40qGOeSC', 'Xxx2', 'Xxx2', 'seed20260408_05@huagong.test', '15320861012', 'platform_admin', 'verified', 'active', 'test_seed_final', '权限管理员定稿账号', 1, 1),
  ('TESTU_20260408_06', '15320861013', '$2b$12$bIeVOb18EtUuxsxXv7RX5ucQHqt4KmbhoAHADf7EZ2EzxDwzCSA2q', 'Xxx3', 'Xxx3', 'seed20260408_06@huagong.test', '15320861013', 'platform_admin', 'verified', 'active', 'test_seed_final', '审计管理员定稿账号', 1, 1),
  ('TESTU_20260408_07', '15320861014', '$2b$12$ifPqDJKbhdb0c4U/lRakKeLwMV/KKGlRe/rXj0/ugx8RqtmPqxiPC', 'Xxx4', 'Xxx4', 'seed20260408_07@huagong.test', '15320861014', 'personal', 'verified', 'active', 'test_seed_final', '外部个人用户定稿账号', 1, 1),
  ('TESTU_20260408_08', '15320861015', '$2b$12$5FamUx4XZSYNpdh9lePoLOceGWjSg2OzHDI62zSKJgWi87QVaKJM2', 'Xxx5', 'Xxx5', 'seed20260408_08@huagong.test', '15320861015', 'enterprise', 'verified', 'active', 'test_seed_final', '企业管理人员定稿账号', 1, 1),
  ('TESTU_20260408_09', '15320861016', '$2b$12$fgy.pJTwAyScln0SfDlds.oFqmSta99BnZE/Xl3AXIc6JoQGL.l0S', 'Xxx6', 'Xxx6', 'seed20260408_09@huagong.test', '15320861016', 'enterprise', 'verified', 'active', 'test_seed_final', '企业人员1定稿账号', 1, 1),
  ('TESTU_20260408_10', '15320861017', '$2b$12$7WbEq5iOLmO9DxUU/1dU7uNmfE3PAXUpfe2Ndq4KIwsnZ5uSc5ngC', 'Xxx7', 'Xxx7', 'seed20260408_10@huagong.test', '15320861017', 'enterprise', 'verified', 'active', 'test_seed_final', '企业人员2定稿账号', 1, 1),
  ('TESTU_20260408_11', '15320861018', '$2b$12$j1rIscM.Yz6hBdIG.SIw3OzYTnfHHzaxOypiMw5sokN6YiYChTQYO', 'Xxx8', 'Xxx8', 'seed20260408_11@huagong.test', '15320861018', 'government', 'verified', 'active', 'test_seed_final', '政府人员1定稿账号', 1, 1),
  ('TESTU_20260408_12', '15320861019', '$2b$12$3VJ2co5bDEarQMDplohEwOLfMajfpvQTBoHEYUXDAhMGtje6CtfUu', 'Xxx9', 'Xxx9', 'seed20260408_12@huagong.test', '15320861019', 'government', 'verified', 'active', 'test_seed_final', '政府人员2定稿账号', 1, 1),
  ('TESTU_20260408_13', '15320861020', '$2b$12$AcN1TNWgx1.zSmle98EhiuV902XVscy5WsrnGJH7O7JKQPg4LPrgC', 'Xxx10', 'Xxx10', 'seed20260408_13@huagong.test', '15320861020', 'internal', 'verified', 'active', 'test_seed_final', '公司高层定稿账号', 1, 1),
  ('TESTU_20260408_14', '15320861021', '$2b$12$tt2Lbqzxpw9QyQabrFIaVOkbxSszFc.vJATagPYLPTB4jOF/q8qt2', '冯怡', '冯怡', 'seed20260408_14@huagong.test', '15320861021', 'internal', 'verified', 'active', 'test_seed_final', '项目经理1定稿账号', 1, 1),
  ('TESTU_20260408_15', '15320861022', '$2b$12$DmD1Ejqy7bNTuBnwJTaB/e5WB5i0hScpjm6pgfUoTG71V3iIq.cii', 'Xxx11', 'Xxx11', 'seed20260408_15@huagong.test', '15320861022', 'internal', 'verified', 'active', 'test_seed_final', '项目经理2定稿账号', 1, 1),
  ('TESTU_20260408_16', '15320861023', '$2b$12$aEkCaNg1QblO0ImVaKntbOmtXXK3Sdns1UTJoNoFMGtzCrdrD/0ou', '王鸣浩', '王鸣浩', 'seed20260408_16@huagong.test', '15320861023', 'internal', 'verified', 'active', 'test_seed_final', '行政人员定稿账号', 1, 1),
  ('TESTU_20260408_17', '15320861024', '$2b$12$roS7axX7GIJRnw5wnF5A5eglAVaAuTbnHHtbDgFvPQ5ql2xLmlRRO', 'Xxx12', 'Xxx12', 'seed20260408_17@huagong.test', '15320861024', 'internal', 'verified', 'active', 'test_seed_final', '财务人员定稿账号', 1, 1),
  ('TESTU_20260408_18', '15320861025', '$2b$12$Z3Ho5yc3M.FGtrPtbtfQQurDyl68TU/ptCcRWyLjURhwcW3Y75ic6', '王彬', '王彬', 'seed20260408_18@huagong.test', '15320861025', 'internal', 'verified', 'active', 'test_seed_final', '检查老师1定稿账号', 1, 1),
  ('TESTU_20260408_19', '15320861026', '$2b$12$8UntMQjWzRx.4Sjm9MW0Neq9cXuhd0LWcLiloaSmW1Xfg9yFsGOYq', '陆叶青', '陆叶青', 'seed20260408_19@huagong.test', '15320861026', 'internal', 'verified', 'active', 'test_seed_final', '检查老师2定稿账号', 1, 1),
  ('TESTU_20260408_20', '15320861027', '$2b$12$Wup1W.6iudlgF1xOmj6p2uMjuVUu7rNEmTrK.72pHsWlgdSbI/QcK', 'Xxx13', 'Xxx13', 'seed20260408_20@huagong.test', '15320861027', 'internal', 'verified', 'active', 'test_seed_final', '检查老师3定稿账号', 1, 1),
  ('TESTU_20260408_21', '15320861028', '$2b$12$27gGyoXhtiKSlN4VQAhbQeZuqrhI1Db/w6Niq4WYEsIjuaOKt0m72', 'Xxx14', 'Xxx14', 'seed20260408_21@huagong.test', '15320861028', 'internal', 'verified', 'active', 'test_seed_final', '实习人员定稿账号', 1, 1)
ON DUPLICATE KEY UPDATE
  login_name = VALUES(login_name),
  password_hash = VALUES(password_hash),
  display_name = VALUES(display_name),
  real_name = VALUES(real_name),
  email = VALUES(email),
  mobile = VALUES(mobile),
  user_type = VALUES(user_type),
  identity_status = VALUES(identity_status),
  account_status = VALUES(account_status),
  source_channel = VALUES(source_channel),
  remark = VALUES(remark),
  updated_by = VALUES(updated_by);

INSERT INTO sys_user_org_relations (
  relation_code, user_id, org_id, relation_type, identity_in_org,
  is_primary, is_default_login_org, relation_status, remark, created_by, updated_by
)
SELECT
  seed.relation_code,
  u.id,
  o.id,
  seed.relation_type,
  seed.identity_in_org,
  1,
  1,
  'active',
  '2026-04-08 账号矩阵组织关系',
  1,
  1
FROM (
  SELECT 'TESTU_20260408_01' AS user_code, 'TEST_UOR_20260408_01' AS relation_code, 'ORG_TEST_PLATFORM_CENTER' AS org_code, 'owner' AS relation_type, 'platform_super_admin' AS identity_in_org
  UNION ALL SELECT 'TESTU_20260408_02', 'TEST_UOR_20260408_02', 'ORG_TEST_PLATFORM_CENTER', 'admin', 'platform_sys_admin'
  UNION ALL SELECT 'TESTU_20260408_03', 'TEST_UOR_20260408_03', 'ORG_TEST_PLATFORM_CENTER', 'admin', 'platform_sys_admin'
  UNION ALL SELECT 'TESTU_20260408_04', 'TEST_UOR_20260408_04', 'ORG_TEST_PLATFORM_CENTER', 'admin', 'platform_ops_admin'
  UNION ALL SELECT 'TESTU_20260408_05', 'TEST_UOR_20260408_05', 'ORG_TEST_PLATFORM_CENTER', 'admin', 'permission_admin'
  UNION ALL SELECT 'TESTU_20260408_06', 'TEST_UOR_20260408_06', 'ORG_TEST_PLATFORM_CENTER', 'admin', 'audit_admin'
  UNION ALL SELECT 'TESTU_20260408_07', 'TEST_UOR_20260408_07', 'ORG_TEST_EXTERNAL_USERS', 'member', 'external_personal_user'
  UNION ALL SELECT 'TESTU_20260408_08', 'TEST_UOR_20260408_08', 'ORG_TEST_ENTERPRISE_HUAGONG', 'owner', 'enterprise_admin'
  UNION ALL SELECT 'TESTU_20260408_09', 'TEST_UOR_20260408_09', 'ORG_TEST_ENTERPRISE_HUAGONG', 'member', 'enterprise_member'
  UNION ALL SELECT 'TESTU_20260408_10', 'TEST_UOR_20260408_10', 'ORG_TEST_ENTERPRISE_HUAGONG', 'member', 'enterprise_member'
  UNION ALL SELECT 'TESTU_20260408_11', 'TEST_UOR_20260408_11', 'ORG_TEST_GOV_SONGJIANG', 'admin', 'government_regulator'
  UNION ALL SELECT 'TESTU_20260408_12', 'TEST_UOR_20260408_12', 'ORG_TEST_GOV_SONGJIANG', 'member', 'government_analyst'
  UNION ALL SELECT 'TESTU_20260408_13', 'TEST_UOR_20260408_13', 'ORG_TEST_INTERNAL_TEAM', 'member', 'company_executive'
  UNION ALL SELECT 'TESTU_20260408_14', 'TEST_UOR_20260408_14', 'ORG_TEST_INTERNAL_TEAM', 'project_manager', 'project_manager'
  UNION ALL SELECT 'TESTU_20260408_15', 'TEST_UOR_20260408_15', 'ORG_TEST_INTERNAL_TEAM', 'project_manager', 'project_manager'
  UNION ALL SELECT 'TESTU_20260408_16', 'TEST_UOR_20260408_16', 'ORG_TEST_INTERNAL_TEAM', 'employee', 'administrative_staff'
  UNION ALL SELECT 'TESTU_20260408_17', 'TEST_UOR_20260408_17', 'ORG_TEST_INTERNAL_TEAM', 'employee', 'financial_staff'
  UNION ALL SELECT 'TESTU_20260408_18', 'TEST_UOR_20260408_18', 'ORG_TEST_INTERNAL_TEAM', 'employee', 'inspection_teacher'
  UNION ALL SELECT 'TESTU_20260408_19', 'TEST_UOR_20260408_19', 'ORG_TEST_INTERNAL_TEAM', 'employee', 'inspection_teacher'
  UNION ALL SELECT 'TESTU_20260408_20', 'TEST_UOR_20260408_20', 'ORG_TEST_INTERNAL_TEAM', 'employee', 'inspection_teacher'
  UNION ALL SELECT 'TESTU_20260408_21', 'TEST_UOR_20260408_21', 'ORG_TEST_INTERNAL_TEAM', 'employee', 'intern_staff'
) seed
JOIN sys_users u
  ON u.user_code = seed.user_code
JOIN sys_organizations o
  ON o.org_code = seed.org_code
ON DUPLICATE KEY UPDATE
  org_id = VALUES(org_id),
  relation_type = VALUES(relation_type),
  identity_in_org = VALUES(identity_in_org),
  is_primary = VALUES(is_primary),
  is_default_login_org = VALUES(is_default_login_org),
  relation_status = VALUES(relation_status),
  remark = VALUES(remark),
  updated_by = VALUES(updated_by);

INSERT INTO sys_user_roles (
  user_id, org_id, role_id, source_type, assignment_status, created_by, updated_by
)
SELECT
  u.id,
  o.id,
  r.id,
  'manual',
  'active',
  1,
  1
FROM (
  SELECT 'TESTU_20260408_01' AS user_code, 'ORG_TEST_PLATFORM_CENTER' AS org_code, 'platform_super_admin' AS role_code
  UNION ALL SELECT 'TESTU_20260408_02', 'ORG_TEST_PLATFORM_CENTER', 'platform_sys_admin'
  UNION ALL SELECT 'TESTU_20260408_03', 'ORG_TEST_PLATFORM_CENTER', 'platform_sys_admin'
  UNION ALL SELECT 'TESTU_20260408_04', 'ORG_TEST_PLATFORM_CENTER', 'platform_ops_admin'
  UNION ALL SELECT 'TESTU_20260408_05', 'ORG_TEST_PLATFORM_CENTER', 'permission_admin'
  UNION ALL SELECT 'TESTU_20260408_06', 'ORG_TEST_PLATFORM_CENTER', 'audit_admin'
  UNION ALL SELECT 'TESTU_20260408_07', 'ORG_TEST_EXTERNAL_USERS', 'external_personal_user'
  UNION ALL SELECT 'TESTU_20260408_08', 'ORG_TEST_ENTERPRISE_HUAGONG', 'enterprise_admin'
  UNION ALL SELECT 'TESTU_20260408_09', 'ORG_TEST_ENTERPRISE_HUAGONG', 'enterprise_member'
  UNION ALL SELECT 'TESTU_20260408_10', 'ORG_TEST_ENTERPRISE_HUAGONG', 'enterprise_member'
  UNION ALL SELECT 'TESTU_20260408_11', 'ORG_TEST_GOV_SONGJIANG', 'government_regulator'
  UNION ALL SELECT 'TESTU_20260408_12', 'ORG_TEST_GOV_SONGJIANG', 'government_analyst'
  UNION ALL SELECT 'TESTU_20260408_13', 'ORG_TEST_INTERNAL_TEAM', 'company_executive'
  UNION ALL SELECT 'TESTU_20260408_14', 'ORG_TEST_INTERNAL_TEAM', 'project_manager'
  UNION ALL SELECT 'TESTU_20260408_15', 'ORG_TEST_INTERNAL_TEAM', 'project_manager'
  UNION ALL SELECT 'TESTU_20260408_16', 'ORG_TEST_INTERNAL_TEAM', 'administrative_staff'
  UNION ALL SELECT 'TESTU_20260408_17', 'ORG_TEST_INTERNAL_TEAM', 'financial_staff'
  UNION ALL SELECT 'TESTU_20260408_18', 'ORG_TEST_INTERNAL_TEAM', 'inspection_teacher'
  UNION ALL SELECT 'TESTU_20260408_19', 'ORG_TEST_INTERNAL_TEAM', 'inspection_teacher'
  UNION ALL SELECT 'TESTU_20260408_20', 'ORG_TEST_INTERNAL_TEAM', 'inspection_teacher'
  UNION ALL SELECT 'TESTU_20260408_21', 'ORG_TEST_INTERNAL_TEAM', 'intern_staff'
) seed
JOIN sys_users u
  ON u.user_code = seed.user_code
JOIN sys_organizations o
  ON o.org_code = seed.org_code
JOIN sys_roles r
  ON r.role_code = seed.role_code
ON DUPLICATE KEY UPDATE
  assignment_status = VALUES(assignment_status),
  updated_by = VALUES(updated_by);

INSERT INTO ops_subscriptions (
  subscription_code, target_type, target_user_id, target_org_id, package_id, order_id,
  subscription_status, quota_snapshot, auto_renew_flag, start_at, end_at, activated_at,
  expired_at, granted_by, created_by, updated_by
)
SELECT
  seed.subscription_code,
  seed.target_type,
  CASE WHEN seed.target_type = 'user' THEN u.id ELSE NULL END,
  CASE WHEN seed.target_type = 'organization' THEN o.id ELSE NULL END,
  p.id,
  NULL,
  'active',
  JSON_OBJECT('seed_group', seed.seed_group, 'seed_version', '2026-04-08-final'),
  0,
  CURRENT_TIMESTAMP(3),
  DATE_ADD(CURRENT_TIMESTAMP(3), INTERVAL 3650 DAY),
  CURRENT_TIMESTAMP(3),
  NULL,
  1,
  1,
  1
FROM (
  SELECT 'TESTSUB_20260408_01' AS subscription_code, 'organization' AS target_type, 'ORG_TEST_PLATFORM_CENTER' AS target_code, 'pkg_internal_only' AS package_code, 'platform_center' AS seed_group
  UNION ALL SELECT 'TESTSUB_20260408_02', 'organization', 'ORG_TEST_INTERNAL_TEAM', 'pkg_internal_only', 'internal_team'
  UNION ALL SELECT 'TESTSUB_20260408_03', 'user', 'TESTU_20260408_07', 'pkg_personal_free', 'external_personal'
  UNION ALL SELECT 'TESTSUB_20260408_04', 'organization', 'ORG_TEST_ENTERPRISE_HUAGONG', 'pkg_enterprise_service', 'enterprise_org'
  UNION ALL SELECT 'TESTSUB_20260408_05', 'organization', 'ORG_TEST_GOV_SONGJIANG', 'pkg_government_full', 'government_org'
) seed
JOIN ops_packages p
  ON p.package_code = seed.package_code
LEFT JOIN sys_users u
  ON seed.target_type = 'user'
 AND u.user_code = seed.target_code
LEFT JOIN sys_organizations o
  ON seed.target_type = 'organization'
 AND o.org_code = seed.target_code
ON DUPLICATE KEY UPDATE
  target_user_id = VALUES(target_user_id),
  target_org_id = VALUES(target_org_id),
  package_id = VALUES(package_id),
  subscription_status = VALUES(subscription_status),
  quota_snapshot = VALUES(quota_snapshot),
  auto_renew_flag = VALUES(auto_renew_flag),
  start_at = VALUES(start_at),
  end_at = VALUES(end_at),
  activated_at = VALUES(activated_at),
  expired_at = VALUES(expired_at),
  granted_by = VALUES(granted_by),
  updated_by = VALUES(updated_by);
