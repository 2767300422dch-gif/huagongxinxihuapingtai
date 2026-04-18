USE huagong_platform;

DROP TABLE IF EXISTS ops_usage_records;
DROP TABLE IF EXISTS ops_download_auths;
DROP TABLE IF EXISTS ops_payments;
DROP TABLE IF EXISTS ops_orders;
DROP TABLE IF EXISTS ops_subscriptions;
DROP TABLE IF EXISTS ops_package_features;
DROP TABLE IF EXISTS ops_features;
DROP TABLE IF EXISTS ops_packages;

CREATE TABLE ops_packages (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  package_code VARCHAR(64) NOT NULL,
  package_name VARCHAR(100) NOT NULL,
  package_level INT NOT NULL DEFAULT 1,
  target_type ENUM('personal','enterprise','government','internal') NOT NULL,
  billing_type ENUM('free','trial','subscription','one_time') NOT NULL DEFAULT 'subscription',
  duration_days INT NULL,
  member_limit INT NULL,
  ai_quota INT NULL,
  report_download_quota INT NULL,
  price_amount DECIMAL(18,2) NOT NULL DEFAULT 0.00,
  currency_code VARCHAR(16) NOT NULL DEFAULT 'CNY',
  status ENUM('draft','active','inactive') NOT NULL DEFAULT 'active',
  sort_no INT NOT NULL DEFAULT 0,
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_ops_packages_package_code (package_code),
  KEY idx_ops_packages_target_status (target_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ops_features (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  feature_code VARCHAR(64) NOT NULL,
  feature_name VARCHAR(100) NOT NULL,
  module_code VARCHAR(64) NOT NULL,
  feature_type ENUM('module_access','action','download','ai_usage','member_limit','quota') NOT NULL,
  unit_type ENUM('switch','count','day','user') NOT NULL DEFAULT 'switch',
  default_quota DECIMAL(18,2) NULL,
  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_ops_features_feature_code (feature_code),
  KEY idx_ops_features_module (module_code),
  KEY idx_ops_features_type_status (feature_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ops_package_features (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  package_id BIGINT UNSIGNED NOT NULL,
  feature_id BIGINT UNSIGNED NOT NULL,
  enabled_flag TINYINT(1) NOT NULL DEFAULT 1,
  quota_value DECIMAL(18,2) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_ops_package_features_unique (package_id, feature_id),
  KEY idx_ops_package_features_feature (feature_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ops_orders (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  order_no VARCHAR(64) NOT NULL,
  buyer_type ENUM('user','organization') NOT NULL,
  buyer_user_id BIGINT UNSIGNED NULL,
  buyer_org_id BIGINT UNSIGNED NULL,
  package_id BIGINT UNSIGNED NOT NULL,
  order_status ENUM('pending','paid','canceled','expired','refunded') NOT NULL DEFAULT 'pending',
  amount_total DECIMAL(18,2) NOT NULL DEFAULT 0.00,
  discount_amount DECIMAL(18,2) NOT NULL DEFAULT 0.00,
  payable_amount DECIMAL(18,2) NOT NULL DEFAULT 0.00,
  currency_code VARCHAR(16) NOT NULL DEFAULT 'CNY',
  placed_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  paid_at DATETIME(3) NULL,
  canceled_at DATETIME(3) NULL,
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_ops_orders_order_no (order_no),
  KEY idx_ops_orders_buyer_user (buyer_user_id),
  KEY idx_ops_orders_buyer_org (buyer_org_id),
  KEY idx_ops_orders_package (package_id),
  KEY idx_ops_orders_status (order_status, placed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ops_subscriptions (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  subscription_code VARCHAR(64) NOT NULL,
  target_type ENUM('user','organization') NOT NULL,
  target_user_id BIGINT UNSIGNED NULL,
  target_org_id BIGINT UNSIGNED NULL,
  package_id BIGINT UNSIGNED NOT NULL,
  order_id BIGINT UNSIGNED NULL,
  subscription_status ENUM('pending','active','expired','canceled','suspended') NOT NULL DEFAULT 'pending',
  quota_snapshot JSON NULL,
  auto_renew_flag TINYINT(1) NOT NULL DEFAULT 0,
  start_at DATETIME(3) NOT NULL,
  end_at DATETIME(3) NOT NULL,
  activated_at DATETIME(3) NULL,
  expired_at DATETIME(3) NULL,
  granted_by BIGINT UNSIGNED NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_ops_subscriptions_code (subscription_code),
  KEY idx_ops_subscriptions_target_user (target_user_id),
  KEY idx_ops_subscriptions_target_org (target_org_id),
  KEY idx_ops_subscriptions_package (package_id),
  KEY idx_ops_subscriptions_status_time (subscription_status, start_at, end_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ops_payments (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  payment_no VARCHAR(64) NOT NULL,
  order_id BIGINT UNSIGNED NOT NULL,
  payment_provider VARCHAR(64) NOT NULL,
  payment_channel VARCHAR(64) NOT NULL,
  transaction_no VARCHAR(128) NULL,
  payment_status ENUM('pending','paid','failed','refunded') NOT NULL DEFAULT 'pending',
  payment_amount DECIMAL(18,2) NOT NULL DEFAULT 0.00,
  callback_payload JSON NULL,
  paid_at DATETIME(3) NULL,
  refunded_at DATETIME(3) NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_ops_payments_payment_no (payment_no),
  UNIQUE KEY uk_ops_payments_transaction_no (transaction_no),
  KEY idx_ops_payments_order (order_id),
  KEY idx_ops_payments_status (payment_status, paid_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ops_download_auths (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  auth_code VARCHAR(64) NOT NULL,
  target_type ENUM('user','organization') NOT NULL,
  target_user_id BIGINT UNSIGNED NULL,
  target_org_id BIGINT UNSIGNED NULL,
  object_type VARCHAR(64) NOT NULL,
  object_id BIGINT UNSIGNED NOT NULL,
  feature_code VARCHAR(64) NOT NULL,
  max_downloads INT NULL,
  downloaded_count INT NOT NULL DEFAULT 0,
  valid_from DATETIME(3) NULL,
  valid_to DATETIME(3) NULL,
  auth_status ENUM('active','inactive','expired') NOT NULL DEFAULT 'active',
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_by BIGINT UNSIGNED NULL,
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
  deleted_at DATETIME(3) NULL,
  UNIQUE KEY uk_ops_download_auths_code (auth_code),
  KEY idx_ops_download_auths_target_user (target_user_id),
  KEY idx_ops_download_auths_target_org (target_org_id),
  KEY idx_ops_download_auths_object (object_type, object_id),
  KEY idx_ops_download_auths_status (auth_status, valid_to)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ops_usage_records (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  usage_code VARCHAR(64) NOT NULL,
  subscription_id BIGINT UNSIGNED NULL,
  target_type ENUM('user','organization') NOT NULL,
  target_user_id BIGINT UNSIGNED NULL,
  target_org_id BIGINT UNSIGNED NULL,
  feature_id BIGINT UNSIGNED NULL,
  object_type VARCHAR(64) NULL,
  object_id BIGINT UNSIGNED NULL,
  usage_qty DECIMAL(18,2) NOT NULL DEFAULT 1.00,
  usage_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  remark VARCHAR(500) NULL,
  created_by BIGINT UNSIGNED NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  UNIQUE KEY uk_ops_usage_records_code (usage_code),
  KEY idx_ops_usage_records_subscription (subscription_id),
  KEY idx_ops_usage_records_target_user (target_user_id),
  KEY idx_ops_usage_records_target_org (target_org_id),
  KEY idx_ops_usage_records_feature (feature_id, usage_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
