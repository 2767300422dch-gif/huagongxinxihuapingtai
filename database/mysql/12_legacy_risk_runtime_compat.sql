USE huagong_platform;

-- Transitional compatibility tables for the legacy risk report Flask module.
-- These tables let the old module run against huagong_platform before the
-- route layer is fully refactored to the new sys_/risk_report_ schema.

CREATE TABLE IF NOT EXISTS users (
  id INT(11) NOT NULL AUTO_INCREMENT,
  username VARCHAR(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  password VARCHAR(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  role ENUM('admin','customer') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'customer',
  max_reports INT(11) DEFAULT '0' COMMENT 'legacy report quota',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS project (
  id INT(11) NOT NULL AUTO_INCREMENT,
  project_name VARCHAR(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'project name',
  company_name VARCHAR(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'company name',
  product_code VARCHAR(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'legacy product code',
  owner_id INT(11) NOT NULL COMMENT 'legacy owner user id',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_owner (owner_id),
  KEY idx_product (product_code),
  CONSTRAINT fk_compat_project_owner FOREIGN KEY (owner_id) REFERENCES users (id) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS report (
  id INT(11) NOT NULL AUTO_INCREMENT,
  project_id INT(11) NOT NULL COMMENT 'legacy project id',
  report_name VARCHAR(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'report name',
  status ENUM('draft','generated','archived') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'draft',
  created_by INT(11) NOT NULL COMMENT 'legacy creator user id',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  generated_at DATETIME DEFAULT NULL,
  PRIMARY KEY (id),
  KEY idx_project (project_id),
  KEY idx_created_by (created_by),
  KEY idx_project_status (project_id, status),
  CONSTRAINT fk_compat_report_project FOREIGN KEY (project_id) REFERENCES project (id) ON UPDATE CASCADE,
  CONSTRAINT fk_compat_report_creator FOREIGN KEY (created_by) REFERENCES users (id) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS report_content (
  id INT(11) NOT NULL AUTO_INCREMENT,
  report_id INT(11) NOT NULL COMMENT 'legacy report id',
  field_key VARCHAR(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'field key',
  field_value TEXT COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'field value',
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_report_field (report_id, field_key),
  KEY idx_report (report_id),
  CONSTRAINT fk_compat_content_report FOREIGN KEY (report_id) REFERENCES report (id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS report_personnel (
  id INT(11) NOT NULL AUTO_INCREMENT,
  report_id INT(11) NOT NULL COMMENT 'legacy report id',
  role ENUM('leader','deputy','member') COLLATE utf8mb4_unicode_ci NOT NULL,
  name VARCHAR(100) COLLATE utf8mb4_unicode_ci DEFAULT '',
  department VARCHAR(100) COLLATE utf8mb4_unicode_ci DEFAULT '',
  duty VARCHAR(100) COLLATE utf8mb4_unicode_ci DEFAULT '',
  sort_order INT(11) NOT NULL DEFAULT '0',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_report (report_id),
  CONSTRAINT fk_compat_personnel_report FOREIGN KEY (report_id) REFERENCES report (id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO users (id, username, password, role, max_reports, created_at)
SELECT src.id, src.username, src.password, src.role, src.max_reports, src.created_at
FROM risk_system.users src
LEFT JOIN users tgt ON tgt.id = src.id
WHERE tgt.id IS NULL;

INSERT INTO project (id, project_name, company_name, product_code, owner_id, created_at)
SELECT src.id, src.project_name, src.company_name, src.product_code, src.owner_id, src.created_at
FROM risk_system.project src
LEFT JOIN project tgt ON tgt.id = src.id
WHERE tgt.id IS NULL;

INSERT INTO report (id, project_id, report_name, status, created_by, created_at, generated_at)
SELECT src.id, src.project_id, src.report_name, src.status, src.created_by, src.created_at, src.generated_at
FROM risk_system.report src
LEFT JOIN report tgt ON tgt.id = src.id
WHERE tgt.id IS NULL;

INSERT INTO report_content (id, report_id, field_key, field_value, updated_at)
SELECT src.id, src.report_id, src.field_key, src.field_value, src.updated_at
FROM risk_system.report_content src
LEFT JOIN report_content tgt ON tgt.id = src.id
WHERE tgt.id IS NULL;

INSERT INTO report_personnel (id, report_id, role, name, department, duty, sort_order, created_at, updated_at)
SELECT src.id, src.report_id, src.role, src.name, src.department, src.duty, src.sort_order, src.created_at, src.updated_at
FROM risk_system.report_personnel src
LEFT JOIN report_personnel tgt ON tgt.id = src.id
WHERE tgt.id IS NULL;

ALTER TABLE users AUTO_INCREMENT = 1000;
ALTER TABLE project AUTO_INCREMENT = 1000;
ALTER TABLE report AUTO_INCREMENT = 1000;
ALTER TABLE report_content AUTO_INCREMENT = 5000;
ALTER TABLE report_personnel AUTO_INCREMENT = 1000;
