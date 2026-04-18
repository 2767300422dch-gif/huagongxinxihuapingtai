USE huagong_platform;

DROP TABLE IF EXISTS risk_report_outputs;
DROP TABLE IF EXISTS risk_report_ai_results;
DROP TABLE IF EXISTS risk_report_inputs;
DROP TABLE IF EXISTS risk_report_tasks;
DROP TABLE IF EXISTS risk_report_templates;

CREATE TABLE risk_report_templates (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  template_code VARCHAR(64) NOT NULL,
  template_name VARCHAR(100) NOT NULL,
  industry_code VARCHAR(64) NOT NULL,
  scenario_code VARCHAR(64) NULL,
  version_no VARCHAR(32) NOT NULL,
  template_status ENUM('draft','active','inactive','archived') NOT NULL DEFAULT 'draft',
  parameter_schema_json JSON NULL,
  content_schema_json JSON NULL,
  description_text TEXT NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_risk_report_templates_code (template_code),
  KEY idx_risk_report_templates_industry (industry_code),
  KEY idx_risk_report_templates_status (template_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE risk_report_tasks (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_code VARCHAR(64) NOT NULL,
  task_name VARCHAR(200) NOT NULL,
  industry_code VARCHAR(64) NOT NULL,
  scenario_code VARCHAR(64) NULL,
  requester_org_id BIGINT UNSIGNED NULL,
  subject_org_id BIGINT UNSIGNED NULL,
  template_id BIGINT UNSIGNED NOT NULL,
  created_by_user_id BIGINT UNSIGNED NULL,
  task_status ENUM('draft','submitted','processing','waiting_review','completed','failed','archived') NOT NULL DEFAULT 'draft',
  final_version_no INT NOT NULL DEFAULT 0,
  started_at DATETIME(3) NULL,
  completed_at DATETIME(3) NULL,
  error_message VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_risk_report_tasks_code (task_code),
  KEY idx_risk_report_tasks_template (template_id),
  KEY idx_risk_report_tasks_requester_org (requester_org_id),
  KEY idx_risk_report_tasks_subject_org (subject_org_id),
  KEY idx_risk_report_tasks_status (task_status, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE risk_report_inputs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_id BIGINT UNSIGNED NOT NULL,
  input_key VARCHAR(64) NOT NULL,
  input_label VARCHAR(100) NULL,
  input_value_json JSON NULL,
  data_source_type ENUM('manual','import','api','linked_business_data') NOT NULL DEFAULT 'manual',
  source_ref_type VARCHAR(64) NULL,
  source_ref_id BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_risk_report_inputs_task (task_id),
  KEY idx_risk_report_inputs_source (source_ref_type, source_ref_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE risk_report_ai_results (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_id BIGINT UNSIGNED NOT NULL,
  section_code VARCHAR(64) NOT NULL,
  section_name VARCHAR(100) NOT NULL,
  workflow_code VARCHAR(64) NULL,
  workflow_version VARCHAR(32) NULL,
  model_name VARCHAR(64) NULL,
  model_version VARCHAR(64) NULL,
  prompt_snapshot LONGTEXT NULL,
  ai_result_text LONGTEXT NULL,
  ai_result_json JSON NULL,
  result_status ENUM('generated','confirmed','rejected') NOT NULL DEFAULT 'generated',
  generated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  confirmed_by_user_id BIGINT UNSIGNED NULL,
  confirmed_at DATETIME(3) NULL,
  KEY idx_risk_report_ai_results_task (task_id),
  KEY idx_risk_report_ai_results_section (section_code),
  KEY idx_risk_report_ai_results_status (result_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE risk_report_outputs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  output_code VARCHAR(64) NOT NULL,
  task_id BIGINT UNSIGNED NOT NULL,
  output_type ENUM('docx','pdf','html','json') NOT NULL DEFAULT 'docx',
  final_file_id BIGINT UNSIGNED NULL,
  final_title VARCHAR(200) NULL,
  final_summary LONGTEXT NULL,
  version_no INT NOT NULL DEFAULT 1,
  review_status ENUM('draft','confirmed','rejected') NOT NULL DEFAULT 'draft',
  reviewed_by_user_id BIGINT UNSIGNED NULL,
  reviewed_at DATETIME(3) NULL,
  exported_at DATETIME(3) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_risk_report_outputs_code (output_code),
  KEY idx_risk_report_outputs_task (task_id),
  KEY idx_risk_report_outputs_file (final_file_id),
  KEY idx_risk_report_outputs_review (review_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
