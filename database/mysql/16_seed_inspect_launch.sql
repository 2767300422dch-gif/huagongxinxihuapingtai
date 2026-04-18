USE huagong_platform;

SET NAMES utf8mb4;

INSERT INTO sys_organizations (
  org_code, org_name, org_short_name, org_type, parent_org_id, root_org_id, org_level,
  region_code, industry_code, auth_status, service_status, contact_person, contact_mobile,
  contact_email, certification_no, certified_at, sort_no, remark, created_by, updated_by
)
SELECT
  seed.org_code,
  seed.org_name,
  seed.org_short_name,
  'project_department',
  parent.id,
  COALESCE(parent.root_org_id, parent.id),
  parent.org_level + 1,
  seed.region_code,
  'park',
  'not_required',
  'active',
  seed.contact_person,
  seed.contact_mobile,
  seed.contact_email,
  NULL,
  NULL,
  seed.sort_no,
  '检查报告中心一期测试项目部',
  1,
  1
FROM (
  SELECT
    'ORG_TEST_PROJECT_DEPT_A' AS org_code,
    '华东检查项目部' AS org_name,
    '华东项目部' AS org_short_name,
    'CN-SH' AS region_code,
    '冯怡' AS contact_person,
    '15320861021' AS contact_mobile,
    'seed20260408_14@huagong.test' AS contact_email,
    231 AS sort_no
  UNION ALL
  SELECT
    'ORG_TEST_PROJECT_DEPT_B',
    '浦江检查项目部',
    '浦江项目部',
    'CN-SH',
    '王彬',
    '15320861025',
    'seed20260408_18@huagong.test',
    232
  UNION ALL
  SELECT
    'ORG_TEST_PROJECT_DEPT_C',
    '滨海检查项目部',
    '滨海项目部',
    'CN-SH',
    'Xxx11',
    '15320861022',
    'seed20260408_15@huagong.test',
    233
) seed
JOIN sys_organizations parent
  ON parent.org_code = 'ORG_TEST_INTERNAL_TEAM'
ON DUPLICATE KEY UPDATE
  org_name = VALUES(org_name),
  org_short_name = VALUES(org_short_name),
  parent_org_id = VALUES(parent_org_id),
  root_org_id = VALUES(root_org_id),
  org_level = VALUES(org_level),
  region_code = VALUES(region_code),
  industry_code = VALUES(industry_code),
  auth_status = VALUES(auth_status),
  service_status = VALUES(service_status),
  contact_person = VALUES(contact_person),
  contact_mobile = VALUES(contact_mobile),
  contact_email = VALUES(contact_email),
  sort_no = VALUES(sort_no),
  remark = VALUES(remark),
  updated_by = VALUES(updated_by);

INSERT INTO sys_permissions (
  permission_code, module_id, menu_id, permission_name, permission_type,
  action_key, resource_key, status, remark, created_by, updated_by
)
SELECT
  seed.permission_code,
  m.id,
  mn.id,
  seed.permission_name,
  seed.permission_type,
  seed.action_key,
  seed.resource_key,
  'active',
  seed.remark,
  1,
  1
FROM (
  SELECT 'perm.inspect.view' AS permission_code, '查看检查报告中心' AS permission_name, 'menu' AS permission_type, 'view' AS action_key, 'inspect' AS resource_key, '检查报告模块入口' AS remark
  UNION ALL SELECT 'perm.inspect.upload', '上传检查报告', 'button', 'upload', 'inspect_report', '上传原始检查报告文件'
  UNION ALL SELECT 'perm.inspect.download', '下载检查报告附件', 'button', 'download', 'inspect_report', '下载检查报告附件'
  UNION ALL SELECT 'perm.inspect.edit_self', '编辑本人检查报告', 'button', 'edit_self', 'inspect_report', '检查老师编辑本人报告'
  UNION ALL SELECT 'perm.inspect.delete_self', '删除本人检查报告', 'button', 'delete_self', 'inspect_report', '检查老师删除本人报告'
  UNION ALL SELECT 'perm.inspect.view_project', '查看项目部检查报告', 'data', 'view_project', 'inspect_report', '项目经理查看负责项目部报告'
  UNION ALL SELECT 'perm.inspect.edit_project', '编辑项目部检查报告', 'button', 'edit_project', 'inspect_report', '项目经理编辑负责项目部报告'
  UNION ALL SELECT 'perm.inspect.delete_project', '删除项目部检查报告', 'button', 'delete_project', 'inspect_report', '项目经理删除负责项目部报告'
  UNION ALL SELECT 'perm.inspect.view_company', '查看公司检查报告', 'data', 'view_company', 'inspect_report', '公司高层查看公司范围报告'
  UNION ALL SELECT 'perm.inspect.view_all', '查看全部检查报告', 'data', 'view_all', 'inspect_report', '平台管理员查看全部报告'
  UNION ALL SELECT 'perm.inspect.edit_all', '编辑全部检查报告', 'button', 'edit_all', 'inspect_report', '平台管理员编辑全部报告'
  UNION ALL SELECT 'perm.inspect.delete_all', '删除全部检查报告', 'button', 'delete_all', 'inspect_report', '平台管理员删除全部报告'
) seed
JOIN sys_modules m
  ON m.module_code = 'inspect_center'
JOIN sys_menus mn
  ON mn.menu_code = 'MENU_INSPECT_ROOT'
ON DUPLICATE KEY UPDATE
  module_id = VALUES(module_id),
  menu_id = VALUES(menu_id),
  permission_name = VALUES(permission_name),
  permission_type = VALUES(permission_type),
  action_key = VALUES(action_key),
  resource_key = VALUES(resource_key),
  status = VALUES(status),
  remark = VALUES(remark),
  updated_by = VALUES(updated_by);

DELETE rp
FROM sys_role_permissions rp
JOIN sys_permissions p
  ON p.id = rp.permission_id
JOIN sys_roles r
  ON r.id = rp.role_id
WHERE p.permission_code LIKE 'perm.inspect.%'
  AND r.role_code NOT IN (
    'inspection_teacher',
    'project_manager',
    'company_executive',
    'platform_super_admin',
    'platform_sys_admin'
  );

INSERT IGNORE INTO sys_role_permissions (role_id, permission_id, grant_scope, created_by)
SELECT r.id, p.id, 'allow', 1
FROM (
  SELECT 'inspection_teacher' AS role_code, 'perm.inspect.view' AS permission_code
  UNION ALL SELECT 'inspection_teacher', 'perm.inspect.upload'
  UNION ALL SELECT 'inspection_teacher', 'perm.inspect.download'
  UNION ALL SELECT 'inspection_teacher', 'perm.inspect.edit_self'
  UNION ALL SELECT 'inspection_teacher', 'perm.inspect.delete_self'
  UNION ALL SELECT 'project_manager', 'perm.inspect.view'
  UNION ALL SELECT 'project_manager', 'perm.inspect.download'
  UNION ALL SELECT 'project_manager', 'perm.inspect.view_project'
  UNION ALL SELECT 'project_manager', 'perm.inspect.edit_project'
  UNION ALL SELECT 'project_manager', 'perm.inspect.delete_project'
  UNION ALL SELECT 'company_executive', 'perm.inspect.view'
  UNION ALL SELECT 'company_executive', 'perm.inspect.download'
  UNION ALL SELECT 'company_executive', 'perm.inspect.view_company'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.view'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.upload'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.download'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.edit_self'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.delete_self'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.view_project'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.edit_project'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.delete_project'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.view_company'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.view_all'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.edit_all'
  UNION ALL SELECT 'platform_super_admin', 'perm.inspect.delete_all'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.view'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.upload'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.download'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.edit_self'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.delete_self'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.view_project'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.edit_project'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.delete_project'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.view_company'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.view_all'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.edit_all'
  UNION ALL SELECT 'platform_sys_admin', 'perm.inspect.delete_all'
) seed
JOIN sys_roles r
  ON r.role_code = seed.role_code
JOIN sys_permissions p
  ON p.permission_code = seed.permission_code;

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
  0,
  0,
  'active',
  '检查报告中心一期项目部归属',
  1,
  1
FROM (
  SELECT 'TEST_INSPECT_REL_PM14_A' AS relation_code, 'TESTU_20260408_14' AS user_code, 'ORG_TEST_PROJECT_DEPT_A' AS org_code, 'project_manager' AS relation_type, 'project_manager' AS identity_in_org
  UNION ALL SELECT 'TEST_INSPECT_REL_PM14_B', 'TESTU_20260408_14', 'ORG_TEST_PROJECT_DEPT_B', 'project_manager', 'project_manager'
  UNION ALL SELECT 'TEST_INSPECT_REL_PM15_C', 'TESTU_20260408_15', 'ORG_TEST_PROJECT_DEPT_C', 'project_manager', 'project_manager'
  UNION ALL SELECT 'TEST_INSPECT_REL_TEACHER18_A', 'TESTU_20260408_18', 'ORG_TEST_PROJECT_DEPT_A', 'employee', 'inspection_teacher'
  UNION ALL SELECT 'TEST_INSPECT_REL_TEACHER19_A', 'TESTU_20260408_19', 'ORG_TEST_PROJECT_DEPT_A', 'employee', 'inspection_teacher'
  UNION ALL SELECT 'TEST_INSPECT_REL_TEACHER20_B', 'TESTU_20260408_20', 'ORG_TEST_PROJECT_DEPT_B', 'employee', 'inspection_teacher'
) seed
JOIN sys_users u
  ON u.user_code = seed.user_code
JOIN sys_organizations o
  ON o.org_code = seed.org_code
ON DUPLICATE KEY UPDATE
  org_id = VALUES(org_id),
  relation_type = VALUES(relation_type),
  identity_in_org = VALUES(identity_in_org),
  relation_status = VALUES(relation_status),
  remark = VALUES(remark),
  updated_by = VALUES(updated_by);
