USE huagong_platform;

DROP TABLE IF EXISTS contract_ai_results;
DROP TABLE IF EXISTS contract_ai_tasks;
DROP TABLE IF EXISTS contract_renewal_tracks;
DROP TABLE IF EXISTS contract_reminders;
DROP TABLE IF EXISTS contract_files;
DROP TABLE IF EXISTS contract_amount_details;
DROP TABLE IF EXISTS contract_records;

CREATE TABLE contract_records (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  contract_code VARCHAR(64) NOT NULL,
  contract_no VARCHAR(100) NOT NULL,
  contract_name VARCHAR(200) NOT NULL,
  customer_name VARCHAR(200) NOT NULL,
  customer_org_id BIGINT UNSIGNED NULL,
  contract_type VARCHAR(64) NULL,
  responsible_user_id BIGINT UNSIGNED NULL,
  responsible_org_id BIGINT UNSIGNED NULL,
  sign_date DATE NULL,
  start_date DATE NULL,
  end_date DATE NULL,
  total_amount DECIMAL(18,2) NULL,
  currency_code VARCHAR(16) NOT NULL DEFAULT 'CNY',
  contract_status ENUM('draft','active','expiring','expired','terminated','archived') NOT NULL DEFAULT 'draft',
  renewal_status ENUM('not_started','tracking','renewed','closed') NOT NULL DEFAULT 'not_started',
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_contract_records_code (contract_code),
  UNIQUE KEY uk_contract_records_no (contract_no),
  KEY idx_contract_records_customer_org (customer_org_id),
  KEY idx_contract_records_responsible_user (responsible_user_id),
  KEY idx_contract_records_status_end_date (contract_status, end_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE contract_amount_details (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  contract_id BIGINT UNSIGNED NOT NULL,
  fiscal_year INT NOT NULL,
  amount_total DECIMAL(18,2) NOT NULL DEFAULT 0.00,
  tax_amount DECIMAL(18,2) NULL,
  received_amount DECIMAL(18,2) NULL,
  unreceived_amount DECIMAL(18,2) NULL,
  currency_code VARCHAR(16) NOT NULL DEFAULT 'CNY',
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_contract_amount_details_unique (contract_id, fiscal_year),
  KEY idx_contract_amount_details_year (fiscal_year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE contract_files (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  contract_id BIGINT UNSIGNED NOT NULL,
  file_id BIGINT UNSIGNED NOT NULL,
  file_role ENUM('main','attachment','supplement') NOT NULL DEFAULT 'attachment',
  uploaded_by_user_id BIGINT UNSIGNED NULL,
  uploaded_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_contract_files_unique (contract_id, file_id),
  KEY idx_contract_files_role (file_role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE contract_reminders (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  contract_id BIGINT UNSIGNED NOT NULL,
  reminder_type ENUM('expiry','payment','renewal','custom') NOT NULL,
  remind_at DATETIME(3) NOT NULL,
  reminder_status ENUM('pending','sent','handled','expired') NOT NULL DEFAULT 'pending',
  receiver_user_id BIGINT UNSIGNED NULL,
  receiver_org_id BIGINT UNSIGNED NULL,
  message_id BIGINT UNSIGNED NULL,
  handled_at DATETIME(3) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_contract_reminders_contract (contract_id),
  KEY idx_contract_reminders_time_status (remind_at, reminder_status),
  KEY idx_contract_reminders_receiver (receiver_user_id, receiver_org_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE contract_renewal_tracks (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  contract_id BIGINT UNSIGNED NOT NULL,
  track_date DATE NOT NULL,
  track_status ENUM('pending','contacted','negotiating','renewed','closed') NOT NULL DEFAULT 'pending',
  content_text TEXT NOT NULL,
  next_action_at DATETIME(3) NULL,
  owner_user_id BIGINT UNSIGNED NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  KEY idx_contract_renewal_tracks_contract (contract_id),
  KEY idx_contract_renewal_tracks_status (track_status),
  KEY idx_contract_renewal_tracks_owner (owner_user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE contract_ai_tasks (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_code VARCHAR(64) NOT NULL,
  contract_id BIGINT UNSIGNED NOT NULL,
  workflow_code VARCHAR(64) NULL,
  workflow_version VARCHAR(32) NULL,
  model_name VARCHAR(64) NULL,
  model_version VARCHAR(64) NULL,
  task_status ENUM('submitted','processing','completed','failed') NOT NULL DEFAULT 'submitted',
  triggered_by_user_id BIGINT UNSIGNED NULL,
  started_at DATETIME(3) NULL,
  completed_at DATETIME(3) NULL,
  error_message VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_contract_ai_tasks_code (task_code),
  KEY idx_contract_ai_tasks_contract (contract_id),
  KEY idx_contract_ai_tasks_status (task_status, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE contract_ai_results (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_id BIGINT UNSIGNED NOT NULL,
  summary_text LONGTEXT NULL,
  payment_terms_text LONGTEXT NULL,
  start_date_value DATE NULL,
  end_date_value DATE NULL,
  responsible_party_text VARCHAR(255) NULL,
  risk_items_json JSON NULL,
  extracted_json JSON NULL,
  confirmed_flag TINYINT(1) NOT NULL DEFAULT 0,
  confirmed_by_user_id BIGINT UNSIGNED NULL,
  confirmed_at DATETIME(3) NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_contract_ai_results_task (task_id),
  KEY idx_contract_ai_results_confirmed (confirmed_flag)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
