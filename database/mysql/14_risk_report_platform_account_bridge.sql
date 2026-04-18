USE huagong_platform;

CREATE TABLE IF NOT EXISTS sys_user_legacy_mappings (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  sys_user_id BIGINT UNSIGNED NOT NULL,
  legacy_system_code VARCHAR(64) NOT NULL,
  legacy_user_id INT NOT NULL,
  legacy_username VARCHAR(64) NOT NULL,
  legacy_role VARCHAR(32) NOT NULL,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  remark VARCHAR(500) NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_user_legacy_mappings_sys (sys_user_id, legacy_system_code, deleted_flag),
  UNIQUE KEY uk_sys_user_legacy_mappings_legacy (legacy_system_code, legacy_user_id, deleted_flag),
  KEY idx_sys_user_legacy_mappings_username (legacy_system_code, legacy_username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
