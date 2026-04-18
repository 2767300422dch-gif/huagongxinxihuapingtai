USE huagong_platform;

-- This script assumes:
-- 1. `huagong_platform` schema has already been created by 00-10 scripts
-- 2. source database `risk_system` is accessible on the same MySQL server
-- 3. the legacy risk report module files already exist under modules/risk_report_system/

CREATE TABLE IF NOT EXISTS mig_risk_system_user_map (
  old_user_id BIGINT UNSIGNED NOT NULL PRIMARY KEY,
  old_username VARCHAR(64) NOT NULL,
  old_role VARCHAR(32) NOT NULL,
  old_max_reports INT NULL,
  new_user_id BIGINT UNSIGNED NOT NULL,
  requester_org_id BIGINT UNSIGNED NULL,
  platform_org_id BIGINT UNSIGNED NULL,
  role_id BIGINT UNSIGNED NOT NULL,
  migrated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_mig_rs_user_new_user (new_user_id),
  KEY idx_mig_rs_user_requester_org (requester_org_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS mig_risk_system_project_map (
  old_project_id BIGINT UNSIGNED NOT NULL PRIMARY KEY,
  old_owner_id BIGINT UNSIGNED NOT NULL,
  old_product_code VARCHAR(64) NOT NULL,
  project_name VARCHAR(200) NULL,
  company_name VARCHAR(200) NULL,
  requester_user_id BIGINT UNSIGNED NOT NULL,
  requester_org_id BIGINT UNSIGNED NOT NULL,
  subject_org_id BIGINT UNSIGNED NOT NULL,
  migrated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_mig_rs_project_requester_user (requester_user_id),
  KEY idx_mig_rs_project_requester_org (requester_org_id),
  KEY idx_mig_rs_project_subject_org (subject_org_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS mig_risk_system_report_map (
  old_report_id BIGINT UNSIGNED NOT NULL PRIMARY KEY,
  old_project_id BIGINT UNSIGNED NOT NULL,
  old_created_by BIGINT UNSIGNED NOT NULL,
  task_id BIGINT UNSIGNED NOT NULL,
  output_id BIGINT UNSIGNED NULL,
  requester_org_id BIGINT UNSIGNED NOT NULL,
  subject_org_id BIGINT UNSIGNED NOT NULL,
  migrated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_mig_rs_report_task (task_id),
  KEY idx_mig_rs_report_output (output_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS mig_risk_system_file_map (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  old_report_id BIGINT UNSIGNED NOT NULL,
  old_field_key VARCHAR(100) NOT NULL,
  old_relative_path VARCHAR(255) NOT NULL,
  file_id BIGINT UNSIGNED NOT NULL,
  task_id BIGINT UNSIGNED NOT NULL,
  migrated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_mig_rs_file_unique (old_report_id, old_field_key, old_relative_path),
  KEY idx_mig_rs_file_file (file_id),
  KEY idx_mig_rs_file_task (task_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO risk_report_templates (
  template_code, template_name, industry_code, scenario_code, version_no,
  template_status, parameter_schema_json, content_schema_json, description_text,
  created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  'legacy_risk_control_v1',
  'Legacy Risk Control Template',
  'park',
  'risk_control',
  '1.0.0',
  'active',
  NULL,
  NULL,
  'Migrated template placeholder for legacy risk_system reports',
  1,
  CURRENT_TIMESTAMP(3),
  1,
  CURRENT_TIMESTAMP(3),
  0,
  NULL
FROM DUAL
WHERE NOT EXISTS (
  SELECT 1
  FROM risk_report_templates
  WHERE template_code = 'legacy_risk_control_v1'
);

INSERT INTO sys_users (
  user_code, login_name, password_hash, display_name, real_name, email, mobile,
  user_type, identity_status, account_status, source_channel, avatar_file_id,
  failed_login_count, last_login_at, last_login_ip, remark,
  created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_RSU_', LPAD(src.id, 6, '0')),
  src.username,
  CONCAT('{legacy_plain}', src.password),
  CASE
    WHEN src.role = 'admin' THEN CONCAT('Legacy Admin ', src.username)
    ELSE CONCAT('Legacy User ', src.username)
  END,
  NULL,
  NULL,
  NULL,
  CASE
    WHEN src.role = 'admin' THEN 'platform_admin'
    ELSE 'enterprise'
  END,
  'not_required',
  'active',
  'legacy_risk_system',
  NULL,
  0,
  NULL,
  NULL,
  CONCAT('legacy_role=', src.role, '; legacy_max_reports=', COALESCE(src.max_reports, 0)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.users src
LEFT JOIN sys_users tgt
  ON tgt.user_code = CONCAT('LEGACY_RSU_', LPAD(src.id, 6, '0'))
WHERE tgt.id IS NULL;

INSERT INTO sys_organizations (
  org_code, org_name, org_short_name, org_type, parent_org_id, root_org_id, org_level,
  region_code, industry_code, auth_status, service_status, contact_person, contact_mobile,
  contact_email, certification_no, certified_at, sort_no, remark,
  created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_REQORG_', LPAD(src.id, 6, '0')),
  CONCAT('Legacy Account ', src.username),
  LEFT(CONCAT('L-', src.username), 100),
  'enterprise',
  NULL,
  NULL,
  1,
  'CN-DEFAULT',
  'park',
  'not_required',
  'active',
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  1000 + src.id,
  'Requester organization created for legacy risk_system customer account',
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.users src
LEFT JOIN sys_organizations tgt
  ON tgt.org_code = CONCAT('LEGACY_REQORG_', LPAD(src.id, 6, '0'))
WHERE src.role = 'customer'
  AND tgt.id IS NULL;

UPDATE sys_organizations
SET root_org_id = id
WHERE org_code LIKE 'LEGACY_REQORG_%'
  AND root_org_id IS NULL;

INSERT INTO sys_organizations (
  org_code, org_name, org_short_name, org_type, parent_org_id, root_org_id, org_level,
  region_code, industry_code, auth_status, service_status, contact_person, contact_mobile,
  contact_email, certification_no, certified_at, sort_no, remark,
  created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_SUBORG_PRJ_', LPAD(p.id, 6, '0')),
  LEFT(COALESCE(NULLIF(TRIM(p.company_name), ''), CONCAT('Legacy Company ', p.id)), 200),
  LEFT(COALESCE(NULLIF(TRIM(p.project_name), ''), NULLIF(TRIM(p.company_name), ''), CONCAT('P', p.id)), 100),
  'enterprise',
  NULL,
  NULL,
  1,
  'CN-DEFAULT',
  CASE
    WHEN p.product_code = 'risk_control' THEN 'park'
    ELSE 'chemical'
  END,
  'not_required',
  'active',
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  2000 + p.id,
  CONCAT('Subject organization created from legacy project ', p.id),
  1,
  COALESCE(p.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(p.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.project p
LEFT JOIN sys_organizations tgt
  ON tgt.org_code = CONCAT('LEGACY_SUBORG_PRJ_', LPAD(p.id, 6, '0'))
WHERE tgt.id IS NULL;

UPDATE sys_organizations
SET root_org_id = id
WHERE org_code LIKE 'LEGACY_SUBORG_PRJ_%'
  AND root_org_id IS NULL;

INSERT INTO sys_user_org_relations (
  relation_code, user_id, org_id, relation_type, identity_in_org,
  is_primary, is_default_login_org, relation_status, effective_from, effective_to,
  remark, created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_UOR_PLATFORM_', LPAD(src.id, 6, '0')),
  u.id,
  o.id,
  'admin',
  'legacy_platform_admin',
  1,
  1,
  'active',
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  NULL,
  'Legacy admin attached to platform organization',
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.users src
JOIN sys_users u
  ON u.user_code = CONCAT('LEGACY_RSU_', LPAD(src.id, 6, '0'))
JOIN sys_organizations o
  ON o.org_code = 'ORG_PLATFORM'
LEFT JOIN sys_user_org_relations rel
  ON rel.relation_code = CONCAT('LEGACY_UOR_PLATFORM_', LPAD(src.id, 6, '0'))
WHERE src.role = 'admin'
  AND rel.id IS NULL;

INSERT INTO sys_user_org_relations (
  relation_code, user_id, org_id, relation_type, identity_in_org,
  is_primary, is_default_login_org, relation_status, effective_from, effective_to,
  remark, created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_UOR_REQ_', LPAD(src.id, 6, '0')),
  u.id,
  o.id,
  'owner',
  'legacy_requester_org_owner',
  1,
  1,
  'active',
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  NULL,
  'Legacy customer account attached to requester organization',
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.users src
JOIN sys_users u
  ON u.user_code = CONCAT('LEGACY_RSU_', LPAD(src.id, 6, '0'))
JOIN sys_organizations o
  ON o.org_code = CONCAT('LEGACY_REQORG_', LPAD(src.id, 6, '0'))
LEFT JOIN sys_user_org_relations rel
  ON rel.relation_code = CONCAT('LEGACY_UOR_REQ_', LPAD(src.id, 6, '0'))
WHERE src.role = 'customer'
  AND rel.id IS NULL;

INSERT INTO sys_user_roles (
  user_id, org_id, role_id, source_type, assignment_status, effective_from, effective_to,
  created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  u.id,
  o.id,
  r.id,
  'sync',
  'active',
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  NULL,
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.users src
JOIN sys_users u
  ON u.user_code = CONCAT('LEGACY_RSU_', LPAD(src.id, 6, '0'))
JOIN sys_organizations o
  ON o.org_code = 'ORG_PLATFORM'
JOIN sys_roles r
  ON r.role_code = 'platform_sys_admin'
LEFT JOIN sys_user_roles ur
  ON ur.user_id = u.id
 AND ur.org_id = o.id
 AND ur.role_id = r.id
 AND ur.deleted_flag = 0
WHERE src.role = 'admin'
  AND ur.id IS NULL;

INSERT INTO sys_user_roles (
  user_id, org_id, role_id, source_type, assignment_status, effective_from, effective_to,
  created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  u.id,
  o.id,
  r.id,
  'sync',
  'active',
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  NULL,
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.users src
JOIN sys_users u
  ON u.user_code = CONCAT('LEGACY_RSU_', LPAD(src.id, 6, '0'))
JOIN sys_organizations o
  ON o.org_code = CONCAT('LEGACY_REQORG_', LPAD(src.id, 6, '0'))
JOIN sys_roles r
  ON r.role_code = 'enterprise_admin'
LEFT JOIN sys_user_roles ur
  ON ur.user_id = u.id
 AND ur.org_id = o.id
 AND ur.role_id = r.id
 AND ur.deleted_flag = 0
WHERE src.role = 'customer'
  AND ur.id IS NULL;

INSERT INTO ops_subscriptions (
  subscription_code, target_type, target_user_id, target_org_id, package_id, order_id,
  subscription_status, quota_snapshot, auto_renew_flag, start_at, end_at, activated_at,
  expired_at, granted_by, created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_RSSUB_', LPAD(src.id, 6, '0')),
  'user',
  u.id,
  NULL,
  p.id,
  NULL,
  'active',
  JSON_OBJECT(
    'legacy_source', 'risk_system',
    'legacy_role', src.role,
    'legacy_max_reports', COALESCE(src.max_reports, 0)
  ),
  0,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  DATE_ADD(COALESCE(src.created_at, CURRENT_TIMESTAMP(3)), INTERVAL 3650 DAY),
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  NULL,
  1,
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.users src
JOIN sys_users u
  ON u.user_code = CONCAT('LEGACY_RSU_', LPAD(src.id, 6, '0'))
JOIN ops_packages p
  ON p.package_code = 'pkg_internal_only'
LEFT JOIN ops_subscriptions s
  ON s.subscription_code = CONCAT('LEGACY_RSSUB_', LPAD(src.id, 6, '0'))
WHERE src.role = 'admin'
  AND s.id IS NULL;

INSERT INTO ops_subscriptions (
  subscription_code, target_type, target_user_id, target_org_id, package_id, order_id,
  subscription_status, quota_snapshot, auto_renew_flag, start_at, end_at, activated_at,
  expired_at, granted_by, created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_RSSUB_', LPAD(src.id, 6, '0')),
  'organization',
  NULL,
  o.id,
  p.id,
  NULL,
  'active',
  JSON_OBJECT(
    'legacy_source', 'risk_system',
    'legacy_role', src.role,
    'legacy_max_reports', COALESCE(src.max_reports, 0)
  ),
  0,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  DATE_ADD(COALESCE(src.created_at, CURRENT_TIMESTAMP(3)), INTERVAL 3650 DAY),
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  NULL,
  1,
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  1,
  COALESCE(src.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.users src
JOIN sys_organizations o
  ON o.org_code = CONCAT('LEGACY_REQORG_', LPAD(src.id, 6, '0'))
JOIN ops_packages p
  ON p.package_code = 'pkg_enterprise_service'
LEFT JOIN ops_subscriptions s
  ON s.subscription_code = CONCAT('LEGACY_RSSUB_', LPAD(src.id, 6, '0'))
WHERE src.role = 'customer'
  AND s.id IS NULL;

DELETE FROM mig_risk_system_user_map;

INSERT INTO mig_risk_system_user_map (
  old_user_id, old_username, old_role, old_max_reports, new_user_id,
  requester_org_id, platform_org_id, role_id
)
SELECT
  src.id,
  src.username,
  src.role,
  src.max_reports,
  u.id,
  req_o.id,
  plat_o.id,
  r.id
FROM risk_system.users src
JOIN sys_users u
  ON u.user_code = CONCAT('LEGACY_RSU_', LPAD(src.id, 6, '0'))
LEFT JOIN sys_organizations req_o
  ON req_o.org_code = CONCAT('LEGACY_REQORG_', LPAD(src.id, 6, '0'))
LEFT JOIN sys_organizations plat_o
  ON plat_o.org_code = 'ORG_PLATFORM'
JOIN sys_roles r
  ON r.role_code = CASE WHEN src.role = 'admin' THEN 'platform_sys_admin' ELSE 'enterprise_admin' END;

DELETE FROM mig_risk_system_project_map;

INSERT INTO mig_risk_system_project_map (
  old_project_id, old_owner_id, old_product_code, project_name, company_name,
  requester_user_id, requester_org_id, subject_org_id
)
SELECT
  p.id,
  p.owner_id,
  p.product_code,
  p.project_name,
  p.company_name,
  um.new_user_id,
  um.requester_org_id,
  subj.id
FROM risk_system.project p
JOIN mig_risk_system_user_map um
  ON um.old_user_id = p.owner_id
JOIN sys_organizations subj
  ON subj.org_code = CONCAT('LEGACY_SUBORG_PRJ_', LPAD(p.id, 6, '0'));

INSERT INTO risk_report_tasks (
  task_code, task_name, industry_code, scenario_code, requester_org_id, subject_org_id,
  template_id, created_by_user_id, task_status, final_version_no, started_at, completed_at,
  error_message, created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_RSTASK_', LPAD(r.id, 6, '0')),
  LEFT(COALESCE(NULLIF(TRIM(r.report_name), ''), NULLIF(TRIM(p.project_name), ''), CONCAT('Legacy Report ', r.id)), 200),
  CASE
    WHEN p.product_code = 'risk_control' THEN 'park'
    ELSE 'chemical'
  END,
  p.product_code,
  pm.requester_org_id,
  pm.subject_org_id,
  tpl.id,
  um.new_user_id,
  CASE
    WHEN r.status = 'generated' THEN 'completed'
    WHEN r.status = 'archived' THEN 'archived'
    ELSE 'draft'
  END,
  CASE
    WHEN r.status = 'generated' THEN 1
    ELSE 0
  END,
  COALESCE(r.created_at, CURRENT_TIMESTAMP(3)),
  r.generated_at,
  NULL,
  um.new_user_id,
  COALESCE(r.created_at, CURRENT_TIMESTAMP(3)),
  um.new_user_id,
  COALESCE(r.generated_at, r.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.report r
JOIN risk_system.project p
  ON p.id = r.project_id
JOIN mig_risk_system_project_map pm
  ON pm.old_project_id = p.id
JOIN mig_risk_system_user_map um
  ON um.old_user_id = r.created_by
JOIN risk_report_templates tpl
  ON tpl.template_code = 'legacy_risk_control_v1'
LEFT JOIN risk_report_tasks t
  ON t.task_code = CONCAT('LEGACY_RSTASK_', LPAD(r.id, 6, '0'))
WHERE t.id IS NULL;

INSERT INTO risk_report_outputs (
  output_code, task_id, output_type, final_file_id, final_title, final_summary,
  version_no, review_status, reviewed_by_user_id, reviewed_at, exported_at,
  created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_RSOUT_', LPAD(r.id, 6, '0')),
  t.id,
  'docx',
  NULL,
  LEFT(COALESCE(NULLIF(TRIM(r.report_name), ''), NULLIF(TRIM(p.project_name), ''), CONCAT('Legacy Report ', r.id)), 200),
  CONCAT(
    'legacy_project_id=', p.id,
    '; legacy_company_name=', COALESCE(p.company_name, ''),
    '; legacy_product_code=', COALESCE(p.product_code, ''),
    '; source_database=risk_system'
  ),
  1,
  CASE
    WHEN r.status = 'generated' THEN 'confirmed'
    ELSE 'draft'
  END,
  um.new_user_id,
  CASE
    WHEN r.status = 'generated' THEN r.generated_at
    ELSE NULL
  END,
  r.generated_at,
  um.new_user_id,
  COALESCE(r.created_at, CURRENT_TIMESTAMP(3)),
  um.new_user_id,
  COALESCE(r.generated_at, r.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.report r
JOIN risk_system.project p
  ON p.id = r.project_id
JOIN risk_report_tasks t
  ON t.task_code = CONCAT('LEGACY_RSTASK_', LPAD(r.id, 6, '0'))
JOIN mig_risk_system_user_map um
  ON um.old_user_id = r.created_by
LEFT JOIN risk_report_outputs o
  ON o.output_code = CONCAT('LEGACY_RSOUT_', LPAD(r.id, 6, '0'))
WHERE o.id IS NULL;

DELETE FROM mig_risk_system_report_map;

INSERT INTO mig_risk_system_report_map (
  old_report_id, old_project_id, old_created_by, task_id, output_id, requester_org_id, subject_org_id
)
SELECT
  r.id,
  r.project_id,
  r.created_by,
  t.id,
  o.id,
  pm.requester_org_id,
  pm.subject_org_id
FROM risk_system.report r
JOIN mig_risk_system_project_map pm
  ON pm.old_project_id = r.project_id
JOIN risk_report_tasks t
  ON t.task_code = CONCAT('LEGACY_RSTASK_', LPAD(r.id, 6, '0'))
LEFT JOIN risk_report_outputs o
  ON o.output_code = CONCAT('LEGACY_RSOUT_', LPAD(r.id, 6, '0'));

INSERT INTO risk_report_inputs (
  task_id, input_key, input_label, input_value_json, data_source_type,
  source_ref_type, source_ref_id, created_at
)
SELECT
  rm.task_id,
  rc.field_key,
  rc.field_key,
  CASE
    WHEN rc.field_value IS NULL OR TRIM(rc.field_value) = '' THEN NULL
    WHEN JSON_VALID(rc.field_value) THEN CAST(rc.field_value AS JSON)
    ELSE JSON_OBJECT('raw_text', rc.field_value)
  END,
  CASE
    WHEN rc.field_value REGEXP '^report_[0-9]+/.+' THEN 'import'
    ELSE 'linked_business_data'
  END,
  'risk_system.report_content',
  rc.id,
  COALESCE(r.created_at, CURRENT_TIMESTAMP(3))
FROM risk_system.report_content rc
JOIN risk_system.report r
  ON r.id = rc.report_id
JOIN mig_risk_system_report_map rm
  ON rm.old_report_id = rc.report_id
LEFT JOIN risk_report_inputs i
  ON i.task_id = rm.task_id
 AND i.input_key = rc.field_key
WHERE i.id IS NULL;

INSERT INTO risk_report_inputs (
  task_id, input_key, input_label, input_value_json, data_source_type,
  source_ref_type, source_ref_id, created_at
)
SELECT
  rm.task_id,
  'legacy_project_meta',
  'legacy_project_meta',
  JSON_OBJECT(
    'legacy_project_id', p.id,
    'project_name', p.project_name,
    'company_name', p.company_name,
    'product_code', p.product_code,
    'owner_id', p.owner_id,
    'created_at', DATE_FORMAT(p.created_at, '%Y-%m-%d %H:%i:%s')
  ),
  'linked_business_data',
  'risk_system.project',
  p.id,
  COALESCE(p.created_at, CURRENT_TIMESTAMP(3))
FROM risk_system.project p
JOIN mig_risk_system_project_map pm
  ON pm.old_project_id = p.id
JOIN mig_risk_system_report_map rm
  ON rm.old_project_id = p.id
LEFT JOIN risk_report_inputs i
  ON i.task_id = rm.task_id
 AND i.input_key = 'legacy_project_meta'
WHERE i.id IS NULL;

INSERT INTO risk_report_inputs (
  task_id, input_key, input_label, input_value_json, data_source_type,
  source_ref_type, source_ref_id, created_at
)
SELECT
  rm.task_id,
  'legacy_personnel_list',
  'legacy_personnel_list',
  JSON_ARRAYAGG(
    JSON_OBJECT(
      'legacy_personnel_id', rp.id,
      'role', rp.role,
      'name', rp.name,
      'department', rp.department,
      'duty', rp.duty,
      'sort_order', rp.sort_order
    )
  ),
  'linked_business_data',
  'risk_system.report_personnel',
  rp.report_id,
  COALESCE(MAX(rp.created_at), CURRENT_TIMESTAMP(3))
FROM risk_system.report_personnel rp
JOIN mig_risk_system_report_map rm
  ON rm.old_report_id = rp.report_id
LEFT JOIN risk_report_inputs i
  ON i.task_id = rm.task_id
 AND i.input_key = 'legacy_personnel_list'
WHERE i.id IS NULL
GROUP BY rm.task_id, rp.report_id;

INSERT INTO sys_files (
  file_code, storage_provider, bucket_name, object_key, storage_path, original_name,
  stored_name, extension_name, mime_type, size_bytes, checksum_sha256, access_level,
  owner_user_id, owner_org_id, source_module, source_table_name, source_object_id,
  upload_status, uploaded_at, created_by, created_at, updated_by, updated_at, deleted_flag, deleted_at
)
SELECT
  CONCAT('LEGACY_RSFILE_', LPAD(r.id, 6, '0'), '_', LPAD(CRC32(rc.field_value), 10, '0')),
  'local',
  NULL,
  rc.field_value,
  CONCAT('modules/risk_report_system/uploads/', rc.field_value),
  SUBSTRING_INDEX(rc.field_value, '/', -1),
  SUBSTRING_INDEX(rc.field_value, '/', -1),
  LOWER(SUBSTRING_INDEX(SUBSTRING_INDEX(rc.field_value, '/', -1), '.', -1)),
  CASE LOWER(SUBSTRING_INDEX(SUBSTRING_INDEX(rc.field_value, '/', -1), '.', -1))
    WHEN 'png' THEN 'image/png'
    WHEN 'jpg' THEN 'image/jpeg'
    WHEN 'jpeg' THEN 'image/jpeg'
    WHEN 'gif' THEN 'image/gif'
    WHEN 'bmp' THEN 'image/bmp'
    WHEN 'webp' THEN 'image/webp'
    ELSE 'application/octet-stream'
  END,
  0,
  NULL,
  'private',
  um.new_user_id,
  rm.subject_org_id,
  'risk_report_center',
  'risk_report_inputs',
  rm.task_id,
  'uploaded',
  COALESCE(r.created_at, CURRENT_TIMESTAMP(3)),
  um.new_user_id,
  COALESCE(r.created_at, CURRENT_TIMESTAMP(3)),
  um.new_user_id,
  COALESCE(r.created_at, CURRENT_TIMESTAMP(3)),
  0,
  NULL
FROM risk_system.report_content rc
JOIN risk_system.report r
  ON r.id = rc.report_id
JOIN mig_risk_system_report_map rm
  ON rm.old_report_id = r.id
JOIN mig_risk_system_user_map um
  ON um.old_user_id = r.created_by
LEFT JOIN sys_files f
  ON f.file_code = CONCAT('LEGACY_RSFILE_', LPAD(r.id, 6, '0'), '_', LPAD(CRC32(rc.field_value), 10, '0'))
WHERE rc.field_value REGEXP '^report_[0-9]+/.+'
  AND f.id IS NULL;

DELETE FROM mig_risk_system_file_map;

INSERT INTO mig_risk_system_file_map (
  old_report_id, old_field_key, old_relative_path, file_id, task_id
)
SELECT
  r.id,
  rc.field_key,
  rc.field_value,
  f.id,
  rm.task_id
FROM risk_system.report_content rc
JOIN risk_system.report r
  ON r.id = rc.report_id
JOIN mig_risk_system_report_map rm
  ON rm.old_report_id = r.id
JOIN sys_files f
  ON f.file_code = CONCAT('LEGACY_RSFILE_', LPAD(r.id, 6, '0'), '_', LPAD(CRC32(rc.field_value), 10, '0'))
WHERE rc.field_value REGEXP '^report_[0-9]+/.+';

INSERT INTO ops_usage_records (
  usage_code, subscription_id, target_type, target_user_id, target_org_id,
  feature_id, object_type, object_id, usage_qty, usage_at, remark, created_by, created_at
)
SELECT
  CONCAT('LEGACY_RSUSE_', LPAD(r.id, 6, '0')),
  s.id,
  'organization',
  NULL,
  pm.requester_org_id,
  f.id,
  'risk_report_task',
  rm.task_id,
  1.00,
  COALESCE(r.generated_at, r.created_at, CURRENT_TIMESTAMP(3)),
  'Legacy generated report usage backfilled from risk_system',
  um.new_user_id,
  COALESCE(r.generated_at, r.created_at, CURRENT_TIMESTAMP(3))
FROM risk_system.report r
JOIN mig_risk_system_project_map pm
  ON pm.old_project_id = r.project_id
JOIN mig_risk_system_report_map rm
  ON rm.old_report_id = r.id
JOIN mig_risk_system_user_map um
  ON um.old_user_id = r.created_by
JOIN ops_subscriptions s
  ON s.subscription_code = CONCAT('LEGACY_RSSUB_', LPAD(r.created_by, 6, '0'))
JOIN ops_features f
  ON f.feature_code = 'feat_risk_report_generate'
LEFT JOIN ops_usage_records u
  ON u.usage_code = CONCAT('LEGACY_RSUSE_', LPAD(r.id, 6, '0'))
WHERE r.status = 'generated'
  AND u.id IS NULL;

-- Optional verification queries after execution:
-- SELECT COUNT(*) FROM mig_risk_system_user_map;
-- SELECT COUNT(*) FROM mig_risk_system_project_map;
-- SELECT COUNT(*) FROM mig_risk_system_report_map;
-- SELECT COUNT(*) FROM mig_risk_system_file_map;
-- SELECT task_status, COUNT(*) FROM risk_report_tasks WHERE task_code LIKE 'LEGACY_RSTASK_%' GROUP BY task_status;
