USE huagong_platform;

DROP TABLE IF EXISTS sys_data_permission_rules;
DROP TABLE IF EXISTS sys_user_roles;
DROP TABLE IF EXISTS sys_role_permissions;
DROP TABLE IF EXISTS sys_permissions;
DROP TABLE IF EXISTS sys_menus;
DROP TABLE IF EXISTS sys_modules;
DROP TABLE IF EXISTS sys_roles;
DROP TABLE IF EXISTS sys_user_org_relations;
DROP TABLE IF EXISTS sys_organizations;
DROP TABLE IF EXISTS sys_users;

CREATE TABLE sys_users (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  user_code VARCHAR(64) NOT NULL,
  login_name VARCHAR(64) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  display_name VARCHAR(100) NOT NULL,
  real_name VARCHAR(100) NULL,
  email VARCHAR(128) NULL,
  mobile VARCHAR(32) NULL,
  user_type ENUM('personal','enterprise','government','internal','platform_admin') NOT NULL,
  identity_status ENUM('not_required','pending','verified','rejected') NOT NULL DEFAULT 'not_required',
  account_status ENUM('pending','active','disabled','locked','expired') NOT NULL DEFAULT 'active',
  source_channel VARCHAR(64) NULL,
  avatar_file_id BIGINT UNSIGNED NULL,
  failed_login_count INT NOT NULL DEFAULT 0,
  last_login_at DATETIME(3) NULL,
  last_login_ip VARCHAR(64) NULL,
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_users_user_code (user_code),
  UNIQUE KEY uk_sys_users_login_name (login_name),
  UNIQUE KEY uk_sys_users_mobile (mobile),
  UNIQUE KEY uk_sys_users_email (email),
  KEY idx_sys_users_type_status (user_type, account_status),
  KEY idx_sys_users_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_organizations (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  org_code VARCHAR(64) NOT NULL,
  org_name VARCHAR(200) NOT NULL,
  org_short_name VARCHAR(100) NULL,
  org_type ENUM('platform','enterprise','government','department','project_department') NOT NULL,
  parent_org_id BIGINT UNSIGNED NULL,
  root_org_id BIGINT UNSIGNED NULL,
  org_level INT NOT NULL DEFAULT 1,
  region_code VARCHAR(64) NULL,
  industry_code VARCHAR(64) NULL,
  auth_status ENUM('not_required','pending','verified','rejected') NOT NULL DEFAULT 'not_required',
  service_status ENUM('active','inactive','suspended') NOT NULL DEFAULT 'active',
  contact_person VARCHAR(100) NULL,
  contact_mobile VARCHAR(32) NULL,
  contact_email VARCHAR(128) NULL,
  certification_no VARCHAR(100) NULL,
  certified_at DATETIME(3) NULL,
  sort_no INT NOT NULL DEFAULT 0,
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_org_org_code (org_code),
  KEY idx_sys_org_parent (parent_org_id),
  KEY idx_sys_org_root (root_org_id),
  KEY idx_sys_org_type_status (org_type, service_status),
  KEY idx_sys_org_region (region_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_user_org_relations (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  relation_code VARCHAR(64) NOT NULL,
  user_id BIGINT UNSIGNED NOT NULL,
  org_id BIGINT UNSIGNED NOT NULL,
  relation_type ENUM('owner','admin','member','employee','project_member','project_manager','observer') NOT NULL,
  identity_in_org VARCHAR(64) NULL,
  is_primary TINYINT(1) NOT NULL DEFAULT 0,
  is_default_login_org TINYINT(1) NOT NULL DEFAULT 0,
  relation_status ENUM('active','inactive','expired') NOT NULL DEFAULT 'active',
  effective_from DATETIME(3) NULL,
  effective_to DATETIME(3) NULL,
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_user_org_relation_code (relation_code),
  UNIQUE KEY uk_sys_user_org_unique (user_id, org_id, relation_type, deleted_flag),
  KEY idx_sys_user_org_user (user_id),
  KEY idx_sys_user_org_org (org_id),
  KEY idx_sys_user_org_status (relation_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_roles (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  role_code VARCHAR(64) NOT NULL,
  role_name VARCHAR(100) NOT NULL,
  role_scope ENUM('platform','organization','department','project','global') NOT NULL,
  role_type ENUM('external','enterprise','government','internal','platform_admin') NOT NULL,
  data_scope_type ENUM('self','department','project','organization','jurisdiction','all','custom') NOT NULL DEFAULT 'self',
  is_system_builtin TINYINT(1) NOT NULL DEFAULT 0,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  sort_no INT NOT NULL DEFAULT 0,
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_roles_role_code (role_code),
  KEY idx_sys_roles_type_status (role_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_modules (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  module_code VARCHAR(64) NOT NULL,
  module_name VARCHAR(100) NOT NULL,
  module_type ENUM('platform','business','operation','ai','report','tool') NOT NULL,
  route_path VARCHAR(255) NULL,
  icon_name VARCHAR(100) NULL,
  sort_no INT NOT NULL DEFAULT 0,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_modules_module_code (module_code),
  KEY idx_sys_modules_type_status (module_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_menus (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  menu_code VARCHAR(64) NOT NULL,
  module_id BIGINT UNSIGNED NULL,
  parent_menu_id BIGINT UNSIGNED NULL,
  menu_name VARCHAR(100) NOT NULL,
  menu_type ENUM('directory','menu','button','link','api_group') NOT NULL,
  route_path VARCHAR(255) NULL,
  component_path VARCHAR(255) NULL,
  permission_key VARCHAR(128) NULL,
  external_url VARCHAR(500) NULL,
  visible_flag TINYINT(1) NOT NULL DEFAULT 1,
  keep_alive_flag TINYINT(1) NOT NULL DEFAULT 0,
  external_flag TINYINT(1) NOT NULL DEFAULT 0,
  sort_no INT NOT NULL DEFAULT 0,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_menus_menu_code (menu_code),
  KEY idx_sys_menus_module (module_id),
  KEY idx_sys_menus_parent (parent_menu_id),
  KEY idx_sys_menus_type_status (menu_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_permissions (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  permission_code VARCHAR(64) NOT NULL,
  module_id BIGINT UNSIGNED NULL,
  menu_id BIGINT UNSIGNED NULL,
  permission_name VARCHAR(100) NOT NULL,
  permission_type ENUM('module','menu','page','button','api','data') NOT NULL,
  action_key VARCHAR(128) NULL,
  resource_key VARCHAR(128) NULL,
  http_method VARCHAR(16) NULL,
  api_path VARCHAR(255) NULL,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_permissions_permission_code (permission_code),
  KEY idx_sys_permissions_module (module_id),
  KEY idx_sys_permissions_menu (menu_id),
  KEY idx_sys_permissions_type_status (permission_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_role_permissions (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  role_id BIGINT UNSIGNED NOT NULL,
  permission_id BIGINT UNSIGNED NOT NULL,
  grant_scope ENUM('allow','deny') NOT NULL DEFAULT 'allow',
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_sys_role_permissions (role_id, permission_id),
  KEY idx_sys_role_permissions_role (role_id),
  KEY idx_sys_role_permissions_permission (permission_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_user_roles (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  user_id BIGINT UNSIGNED NOT NULL,
  org_id BIGINT UNSIGNED NULL,
  role_id BIGINT UNSIGNED NOT NULL,
  source_type ENUM('manual','org_admin','package','system','sync') NOT NULL DEFAULT 'manual',
  assignment_status ENUM('active','inactive','expired') NOT NULL DEFAULT 'active',
  effective_from DATETIME(3) NULL,
  effective_to DATETIME(3) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_user_roles_unique (user_id, org_id, role_id, deleted_flag),
  KEY idx_sys_user_roles_user (user_id),
  KEY idx_sys_user_roles_org (org_id),
  KEY idx_sys_user_roles_role (role_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_data_permission_rules (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  rule_code VARCHAR(64) NOT NULL,
  rule_name VARCHAR(100) NOT NULL,
  role_id BIGINT UNSIGNED NULL,
  org_id BIGINT UNSIGNED NULL,
  module_code VARCHAR(64) NOT NULL,
  object_type VARCHAR(64) NOT NULL,
  scope_type ENUM('self','department','project','organization','jurisdiction','all','custom') NOT NULL,
  custom_expression JSON NULL,
  priority_no INT NOT NULL DEFAULT 100,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_data_permission_rule_code (rule_code),
  KEY idx_sys_data_permission_role (role_id),
  KEY idx_sys_data_permission_org (org_id),
  KEY idx_sys_data_permission_module_object (module_code, object_type),
  KEY idx_sys_data_permission_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
