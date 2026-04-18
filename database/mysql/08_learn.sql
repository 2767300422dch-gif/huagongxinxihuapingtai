USE huagong_platform;

DROP TABLE IF EXISTS learn_access_logs;
DROP TABLE IF EXISTS learn_links;
DROP TABLE IF EXISTS learn_courses;
DROP TABLE IF EXISTS learn_categories;

CREATE TABLE learn_categories (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  category_code VARCHAR(64) NOT NULL,
  parent_category_id BIGINT UNSIGNED NULL,
  category_name VARCHAR(100) NOT NULL,
  sort_no INT NOT NULL DEFAULT 0,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_learn_categories_code (category_code),
  KEY idx_learn_categories_parent (parent_category_id),
  KEY idx_learn_categories_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE learn_courses (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  course_code VARCHAR(64) NOT NULL,
  category_id BIGINT UNSIGNED NULL,
  course_name VARCHAR(200) NOT NULL,
  course_type ENUM('article','video','document','external_link') NOT NULL DEFAULT 'article',
  cover_file_id BIGINT UNSIGNED NULL,
  intro_text TEXT NULL,
  content_url VARCHAR(500) NULL,
  owner_org_id BIGINT UNSIGNED NULL,
  publish_status ENUM('draft','published','offline') NOT NULL DEFAULT 'draft',
  published_at DATETIME(3) NULL,
  view_count BIGINT UNSIGNED NOT NULL DEFAULT 0,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_learn_courses_code (course_code),
  KEY idx_learn_courses_category (category_id),
  KEY idx_learn_courses_owner_org (owner_org_id),
  KEY idx_learn_courses_status (publish_status, published_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE learn_links (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  link_code VARCHAR(64) NOT NULL,
  category_id BIGINT UNSIGNED NULL,
  link_name VARCHAR(200) NOT NULL,
  target_url VARCHAR(500) NOT NULL,
  platform_type ENUM('lowcode','external','internal') NOT NULL DEFAULT 'external',
  access_scope ENUM('public','organization','internal','government') NOT NULL DEFAULT 'public',
  sort_no INT NOT NULL DEFAULT 0,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_learn_links_code (link_code),
  KEY idx_learn_links_category (category_id),
  KEY idx_learn_links_scope_status (access_scope, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE learn_access_logs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  access_code VARCHAR(64) NOT NULL,
  access_type ENUM('course','link') NOT NULL,
  target_id BIGINT UNSIGNED NOT NULL,
  user_id BIGINT UNSIGNED NULL,
  org_id BIGINT UNSIGNED NULL,
  client_type ENUM('web','mobile','admin') NOT NULL DEFAULT 'web',
  access_ip VARCHAR(64) NULL,
  accessed_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_learn_access_logs_code (access_code),
  KEY idx_learn_access_logs_target (access_type, target_id),
  KEY idx_learn_access_logs_user (user_id, accessed_at),
  KEY idx_learn_access_logs_org (org_id, accessed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
