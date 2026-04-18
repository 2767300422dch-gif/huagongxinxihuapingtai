USE huagong_platform;

CREATE TABLE IF NOT EXISTS portrait_workspace_states (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  sys_user_id BIGINT UNSIGNED NOT NULL,
  state_json LONGTEXT NOT NULL,
  active_company_count INT NOT NULL DEFAULT 0,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_portrait_workspace_states_user (sys_user_id),
  KEY idx_portrait_workspace_states_updated (updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
