USE huagong_platform;

DROP TABLE IF EXISTS inspect_summaries;
DROP TABLE IF EXISTS inspect_portrait_links;
DROP TABLE IF EXISTS inspect_analysis_results;
DROP TABLE IF EXISTS inspect_analysis_tasks;
DROP TABLE IF EXISTS inspect_report_files;
DROP TABLE IF EXISTS inspect_reports;

CREATE TABLE inspect_reports (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  report_code VARCHAR(64) NOT NULL,
  report_title VARCHAR(200) NOT NULL,
  project_org_id BIGINT UNSIGNED NULL,
  owner_org_id BIGINT UNSIGNED NULL,
  uploaded_by_user_id BIGINT UNSIGNED NULL,
  inspector_user_id BIGINT UNSIGNED NULL,
  inspect_type VARCHAR(64) NULL,
  report_date DATE NULL,
  source_type ENUM('upload','manual','api') NOT NULL DEFAULT 'upload',
  report_status ENUM('draft','uploaded','processing','completed','archived') NOT NULL DEFAULT 'uploaded',
  summary_text LONGTEXT NULL,
  report_text_snapshot LONGTEXT NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_inspect_reports_code (report_code),
  KEY idx_inspect_reports_project_org (project_org_id),
  KEY idx_inspect_reports_owner_org (owner_org_id),
  KEY idx_inspect_reports_uploaded_by (uploaded_by_user_id),
  KEY idx_inspect_reports_status_date (report_status, report_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE inspect_report_files (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  report_id BIGINT UNSIGNED NOT NULL,
  file_id BIGINT UNSIGNED NOT NULL,
  file_role ENUM('original','parsed','attachment','export') NOT NULL DEFAULT 'original',
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_inspect_report_files_unique (report_id, file_id),
  KEY idx_inspect_report_files_role (file_role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE inspect_analysis_tasks (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_code VARCHAR(64) NOT NULL,
  report_id BIGINT UNSIGNED NOT NULL,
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
  UNIQUE KEY uk_inspect_analysis_tasks_code (task_code),
  KEY idx_inspect_analysis_tasks_report (report_id),
  KEY idx_inspect_analysis_tasks_status (task_status, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE inspect_analysis_results (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_id BIGINT UNSIGNED NOT NULL,
  problem_count INT NULL,
  risk_level_code VARCHAR(32) NULL,
  keywords_json JSON NULL,
  summary_text LONGTEXT NULL,
  risk_categories_json JSON NULL,
  extracted_items_json JSON NULL,
  confirmed_flag TINYINT(1) NOT NULL DEFAULT 0,
  confirmed_by_user_id BIGINT UNSIGNED NULL,
  confirmed_at DATETIME(3) NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  KEY idx_inspect_analysis_results_task (task_id),
  KEY idx_inspect_analysis_results_confirmed (confirmed_flag),
  KEY idx_inspect_analysis_results_risk_level (risk_level_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE inspect_portrait_links (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  report_id BIGINT UNSIGNED NOT NULL,
  portrait_task_id BIGINT UNSIGNED NOT NULL,
  link_type ENUM('input','reference','evidence','summary_source') NOT NULL DEFAULT 'input',
  linked_by_user_id BIGINT UNSIGNED NULL,
  linked_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_inspect_portrait_links_unique (report_id, portrait_task_id, link_type),
  KEY idx_inspect_portrait_links_portrait (portrait_task_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE inspect_summaries (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  summary_code VARCHAR(64) NOT NULL,
  summary_type ENUM('daily','weekly','monthly','quarterly','phase') NOT NULL,
  project_org_id BIGINT UNSIGNED NULL,
  owner_org_id BIGINT UNSIGNED NULL,
  period_start DATE NOT NULL,
  period_end DATE NOT NULL,
  source_scope ENUM('self','project','department','organization') NOT NULL DEFAULT 'project',
  summary_text LONGTEXT NULL,
  output_file_id BIGINT UNSIGNED NULL,
  generated_by_user_id BIGINT UNSIGNED NULL,
  summary_status ENUM('draft','generated','confirmed','archived') NOT NULL DEFAULT 'draft',
  generated_at DATETIME(3) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_inspect_summaries_code (summary_code),
  KEY idx_inspect_summaries_project_org (project_org_id),
  KEY idx_inspect_summaries_owner_org (owner_org_id),
  KEY idx_inspect_summaries_period (period_start, period_end),
  KEY idx_inspect_summaries_status (summary_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
