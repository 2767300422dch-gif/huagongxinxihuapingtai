USE huagong_platform;

DROP TABLE IF EXISTS sys_audit_logs;
DROP TABLE IF EXISTS sys_login_logs;
DROP TABLE IF EXISTS sys_operation_logs;
DROP TABLE IF EXISTS sys_messages;
DROP TABLE IF EXISTS sys_files;
DROP TABLE IF EXISTS sys_dict_items;

CREATE TABLE sys_dict_items (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  dict_type_code VARCHAR(64) NOT NULL,
  item_code VARCHAR(64) NOT NULL,
  item_name VARCHAR(100) NOT NULL,
  item_value VARCHAR(255) NOT NULL,
  parent_item_id BIGINT UNSIGNED NULL,
  sort_no INT NOT NULL DEFAULT 0,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  extra_json JSON NULL,
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_dict_items_unique (dict_type_code, item_code, deleted_flag),
  KEY idx_sys_dict_items_parent (parent_item_id),
  KEY idx_sys_dict_items_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_files (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  file_code VARCHAR(64) NOT NULL,
  storage_provider ENUM('local','minio','oss','s3') NOT NULL DEFAULT 'local',
  bucket_name VARCHAR(100) NULL,
  object_key VARCHAR(255) NULL,
  storage_path VARCHAR(500) NOT NULL,
  original_name VARCHAR(255) NOT NULL,
  stored_name VARCHAR(255) NOT NULL,
  extension_name VARCHAR(32) NULL,
  mime_type VARCHAR(128) NULL,
  size_bytes BIGINT UNSIGNED NOT NULL DEFAULT 0,
  checksum_sha256 VARCHAR(64) NULL,
  access_level ENUM('private','organization','public','paid') NOT NULL DEFAULT 'private',
  owner_user_id BIGINT UNSIGNED NULL,
  owner_org_id BIGINT UNSIGNED NULL,
  source_module VARCHAR(64) NULL,
  source_table_name VARCHAR(64) NULL,
  source_object_id BIGINT UNSIGNED NULL,
  upload_status ENUM('uploaded','archived','deleted') NOT NULL DEFAULT 'uploaded',
  uploaded_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_files_file_code (file_code),
  KEY idx_sys_files_owner_user (owner_user_id),
  KEY idx_sys_files_owner_org (owner_org_id),
  KEY idx_sys_files_source (source_module, source_table_name, source_object_id),
  KEY idx_sys_files_uploaded_at (uploaded_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_messages (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  message_code VARCHAR(64) NOT NULL,
  message_type ENUM('notice','todo','alert','reminder','system') NOT NULL,
  channel_type ENUM('in_app','email','sms','webhook') NOT NULL DEFAULT 'in_app',
  title VARCHAR(200) NOT NULL,
  content_text TEXT NOT NULL,
  recipient_user_id BIGINT UNSIGNED NULL,
  recipient_org_id BIGINT UNSIGNED NULL,
  related_module VARCHAR(64) NULL,
  related_object_type VARCHAR(64) NULL,
  related_object_id BIGINT UNSIGNED NULL,
  priority_level TINYINT NOT NULL DEFAULT 3,
  read_status ENUM('unread','read') NOT NULL DEFAULT 'unread',
  read_at DATETIME(3) NULL,
  expire_at DATETIME(3) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_sys_messages_message_code (message_code),
  KEY idx_sys_messages_recipient_user (recipient_user_id, read_status),
  KEY idx_sys_messages_recipient_org (recipient_org_id),
  KEY idx_sys_messages_expire_at (expire_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_operation_logs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  trace_id VARCHAR(64) NOT NULL,
  operator_user_id BIGINT UNSIGNED NULL,
  operator_org_id BIGINT UNSIGNED NULL,
  module_code VARCHAR(64) NOT NULL,
  object_type VARCHAR(64) NULL,
  object_id BIGINT UNSIGNED NULL,
  operation_type VARCHAR(64) NOT NULL,
  operation_name VARCHAR(100) NOT NULL,
  request_method VARCHAR(16) NULL,
  request_path VARCHAR(255) NULL,
  request_ip VARCHAR(64) NULL,
  request_payload JSON NULL,
  response_status INT NULL,
  response_message VARCHAR(255) NULL,
  success_flag TINYINT(1) NOT NULL DEFAULT 1,
  executed_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_sys_operation_logs_trace (trace_id),
  KEY idx_sys_operation_logs_operator (operator_user_id, executed_at),
  KEY idx_sys_operation_logs_module (module_code, operation_type),
  KEY idx_sys_operation_logs_object (object_type, object_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_login_logs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  login_trace_id VARCHAR(64) NOT NULL,
  user_id BIGINT UNSIGNED NULL,
  login_name VARCHAR(64) NOT NULL,
  login_type ENUM('password','sms','email','sso','oauth') NOT NULL DEFAULT 'password',
  client_type ENUM('web','mobile','api','admin') NOT NULL DEFAULT 'web',
  success_flag TINYINT(1) NOT NULL DEFAULT 1,
  fail_reason VARCHAR(255) NULL,
  login_ip VARCHAR(64) NULL,
  user_agent VARCHAR(500) NULL,
  location_text VARCHAR(255) NULL,
  logged_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_sys_login_logs_trace (login_trace_id),
  KEY idx_sys_login_logs_user (user_id, logged_at),
  KEY idx_sys_login_logs_login_name (login_name),
  KEY idx_sys_login_logs_success (success_flag, logged_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_audit_logs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  audit_code VARCHAR(64) NOT NULL,
  audit_type ENUM('permission_change','package_change','download','ai_task','export','sensitive_view') NOT NULL,
  actor_user_id BIGINT UNSIGNED NULL,
  actor_org_id BIGINT UNSIGNED NULL,
  target_type VARCHAR(64) NOT NULL,
  target_id BIGINT UNSIGNED NULL,
  action_name VARCHAR(100) NOT NULL,
  before_snapshot JSON NULL,
  after_snapshot JSON NULL,
  trace_id VARCHAR(64) NULL,
  audited_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_sys_audit_logs_audit_code (audit_code),
  KEY idx_sys_audit_logs_actor (actor_user_id, audited_at),
  KEY idx_sys_audit_logs_target (target_type, target_id),
  KEY idx_sys_audit_logs_type (audit_type, audited_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
