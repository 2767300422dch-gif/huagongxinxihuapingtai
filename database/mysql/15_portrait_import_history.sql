USE huagong_platform;

CREATE TABLE IF NOT EXISTS portrait_import_histories (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  sys_user_id BIGINT UNSIGNED NOT NULL,
  user_display_name VARCHAR(100) NOT NULL,
  source_filename VARCHAR(255) NOT NULL,
  storage_rel_path VARCHAR(500) NULL,
  company_count INT NOT NULL DEFAULT 0,
  row_count INT NOT NULL DEFAULT 0,
  mapped_cells INT NOT NULL DEFAULT 0,
  source_file_size BIGINT UNSIGNED NOT NULL DEFAULT 0,
  summary_json LONGTEXT NULL,
  snapshot_json LONGTEXT NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_portrait_import_histories_user (sys_user_id, created_at),
  KEY idx_portrait_import_histories_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
