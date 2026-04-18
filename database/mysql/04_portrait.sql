USE huagong_platform;

DROP TABLE IF EXISTS portrait_reports;
DROP TABLE IF EXISTS portrait_result_details;
DROP TABLE IF EXISTS portrait_results;
DROP TABLE IF EXISTS portrait_task_inputs;
DROP TABLE IF EXISTS portrait_tasks;
DROP TABLE IF EXISTS portrait_model_indices;
DROP TABLE IF EXISTS portrait_indices;
DROP TABLE IF EXISTS portrait_models;

CREATE TABLE portrait_models (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  model_code VARCHAR(64) NOT NULL,
  model_name VARCHAR(100) NOT NULL,
  model_type ENUM('enterprise','government') NOT NULL,
  scenario_code VARCHAR(64) NULL,
  version_no VARCHAR(32) NOT NULL,
  model_status ENUM('draft','active','inactive','archived') NOT NULL DEFAULT 'draft',
  published_at DATETIME(3) NULL,
  description_text TEXT NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_portrait_models_code (model_code),
  KEY idx_portrait_models_type_status (model_type, model_status),
  KEY idx_portrait_models_version (version_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE portrait_indices (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  index_code VARCHAR(64) NOT NULL,
  index_name VARCHAR(100) NOT NULL,
  category_code VARCHAR(64) NULL,
  data_type ENUM('number','boolean','string','enum','json') NOT NULL,
  scoring_type ENUM('range','rule','formula','manual') NOT NULL,
  unit_name VARCHAR(32) NULL,
  default_weight DECIMAL(10,4) NULL,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  description_text TEXT NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_portrait_indices_code (index_code),
  KEY idx_portrait_indices_category (category_code),
  KEY idx_portrait_indices_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE portrait_model_indices (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  model_id BIGINT UNSIGNED NOT NULL,
  index_id BIGINT UNSIGNED NOT NULL,
  weight_value DECIMAL(10,4) NOT NULL,
  required_flag TINYINT(1) NOT NULL DEFAULT 1,
  sort_no INT NOT NULL DEFAULT 0,
  scoring_rule_json JSON NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_portrait_model_indices_unique (model_id, index_id),
  KEY idx_portrait_model_indices_index (index_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE portrait_tasks (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_code VARCHAR(64) NOT NULL,
  task_type ENUM('enterprise','government') NOT NULL,
  source_type ENUM('manual','import','report_link','api') NOT NULL DEFAULT 'manual',
  model_id BIGINT UNSIGNED NOT NULL,
  request_org_id BIGINT UNSIGNED NULL,
  subject_org_id BIGINT UNSIGNED NOT NULL,
  triggered_by_user_id BIGINT UNSIGNED NULL,
  task_status ENUM('draft','submitted','processing','completed','failed','archived') NOT NULL DEFAULT 'draft',
  score_total DECIMAL(10,2) NULL,
  level_code VARCHAR(32) NULL,
  error_message VARCHAR(500) NULL,
  started_at DATETIME(3) NULL,
  completed_at DATETIME(3) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_portrait_tasks_code (task_code),
  KEY idx_portrait_tasks_model (model_id),
  KEY idx_portrait_tasks_request_org (request_org_id),
  KEY idx_portrait_tasks_subject_org (subject_org_id),
  KEY idx_portrait_tasks_status (task_status, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE portrait_task_inputs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_id BIGINT UNSIGNED NOT NULL,
  index_id BIGINT UNSIGNED NULL,
  input_key VARCHAR(64) NOT NULL,
  input_label VARCHAR(100) NULL,
  input_source_type ENUM('manual','import','api','linked_report','derived') NOT NULL DEFAULT 'manual',
  raw_value_json JSON NULL,
  normalized_value VARCHAR(255) NULL,
  source_ref_type VARCHAR(64) NULL,
  source_ref_id BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_portrait_task_inputs_task (task_id),
  KEY idx_portrait_task_inputs_index (index_id),
  KEY idx_portrait_task_inputs_source (source_ref_type, source_ref_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE portrait_results (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  result_code VARCHAR(64) NOT NULL,
  task_id BIGINT UNSIGNED NOT NULL,
  result_type ENUM('enterprise_view','government_view','final') NOT NULL DEFAULT 'final',
  score_total DECIMAL(10,2) NOT NULL,
  level_code VARCHAR(32) NOT NULL,
  risk_tags_json JSON NULL,
  summary_text LONGTEXT NULL,
  suggestion_text LONGTEXT NULL,
  version_no INT NOT NULL DEFAULT 1,
  confirmed_flag TINYINT(1) NOT NULL DEFAULT 0,
  confirmed_by_user_id BIGINT UNSIGNED NULL,
  confirmed_at DATETIME(3) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_portrait_results_code (result_code),
  KEY idx_portrait_results_task (task_id),
  KEY idx_portrait_results_level (level_code),
  KEY idx_portrait_results_confirmed (confirmed_flag)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE portrait_result_details (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  result_id BIGINT UNSIGNED NOT NULL,
  index_id BIGINT UNSIGNED NULL,
  input_value_text VARCHAR(255) NULL,
  normalized_value VARCHAR(255) NULL,
  score_value DECIMAL(10,2) NULL,
  weight_value DECIMAL(10,4) NULL,
  weighted_score DECIMAL(10,2) NULL,
  issue_flag TINYINT(1) NOT NULL DEFAULT 0,
  detail_json JSON NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_portrait_result_details_result (result_id),
  KEY idx_portrait_result_details_index (index_id),
  KEY idx_portrait_result_details_issue (issue_flag)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE portrait_reports (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  report_code VARCHAR(64) NOT NULL,
  task_id BIGINT UNSIGNED NOT NULL,
  result_id BIGINT UNSIGNED NOT NULL,
  report_template_code VARCHAR(64) NULL,
  output_file_id BIGINT UNSIGNED NULL,
  report_version_no INT NOT NULL DEFAULT 1,
  access_scope ENUM('enterprise','government','internal') NOT NULL,
  report_status ENUM('draft','generated','downloaded','archived') NOT NULL DEFAULT 'generated',
  generated_by_user_id BIGINT UNSIGNED NULL,
  generated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_portrait_reports_code (report_code),
  KEY idx_portrait_reports_task (task_id),
  KEY idx_portrait_reports_result (result_id),
  KEY idx_portrait_reports_file (output_file_id),
  KEY idx_portrait_reports_scope_status (access_scope, report_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
