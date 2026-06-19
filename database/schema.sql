-- ============================================================
-- 个人记账管理系统 — MySQL 数据库建表脚本
-- 适用版本: MySQL 5.7+
-- 字符集: utf8mb4
-- ============================================================

-- 创建数据库（如尚未创建）
CREATE DATABASE IF NOT EXISTS accounting_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE accounting_db;

-- ============================================================
-- 用户表 (users)
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id           INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
    username     VARCHAR(20)  NOT NULL COMMENT '用户名（3~20位）',
    password_hash VARCHAR(256) NOT NULL COMMENT '密码哈希（Werkzeug scrypt）',
    role         VARCHAR(20)  NOT NULL DEFAULT 'user' COMMENT '角色: user/admin',
    create_time  DATETIME     DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',

    UNIQUE KEY uk_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='用户表';

-- ============================================================
-- 收支记录表 (bills)
-- ============================================================
CREATE TABLE IF NOT EXISTS bills (
    id          INT AUTO_INCREMENT PRIMARY KEY COMMENT '记录ID',
    user_id     INT          NOT NULL COMMENT '所属用户ID',
    type        VARCHAR(10)  NOT NULL DEFAULT 'expense' COMMENT '类型: income(收入) / expense(支出)',
    category    VARCHAR(50)  NOT NULL DEFAULT '其他' COMMENT '分类名称',
    amount      DOUBLE       NOT NULL COMMENT '金额',
    record_date DATE         NOT NULL COMMENT '记录日期',
    remark      VARCHAR(200) DEFAULT '' COMMENT '备注',
    create_time DATETIME     DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

    CONSTRAINT fk_bills_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE,

    INDEX idx_user_id (user_id),
    INDEX idx_type (type),
    INDEX idx_category (category),
    INDEX idx_record_date (record_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='收支记录表';

-- ============================================================
-- 默认管理员账号（密码: admin123）
-- 密码由应用层 Werkzeug 哈希后写入，此处仅作占位说明
-- ============================================================
-- 应用首次启动时会自动创建 admin/admin123
