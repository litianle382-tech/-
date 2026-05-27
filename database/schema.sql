-- 威胁情报管理系统 数据库初始化脚本
-- Database: threat_intel_db

CREATE DATABASE IF NOT EXISTS threat_intel_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE threat_intel_db;

-- 1. 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'analyst', 'viewer') DEFAULT 'analyst',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 2. 告警/IOC 核心表
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ioc_type ENUM('ipv4', 'domain', 'url', 'hash_md5', 'hash_sha1', 'hash_sha256', 'email')
        NOT NULL DEFAULT 'ipv4',
    ioc_value VARCHAR(512) NOT NULL,
    event_type VARCHAR(128) NOT NULL,
    risk_level ENUM('低危', '中危', '高危', '严重') DEFAULT '中危',
    threat_score INT DEFAULT 50 CHECK (threat_score >= 0 AND threat_score <= 100),
    source VARCHAR(64) NOT NULL COMMENT '情报来源标识',
    source_reliability ENUM('A', 'B', 'C', 'D', 'E', 'F') DEFAULT 'D'
        COMMENT '情报源可信度 A=完全可信 F=不可信',
    status ENUM('待处理', '已处置', '误报', '已过期') DEFAULT '待处理',
    description TEXT,
    tags JSON COMMENT '标签数组 ["botnet","c2"]',
    stix_id VARCHAR(128) COMMENT '对应 STIX Indicator ID',
    attack_pattern_id INT COMMENT '关联 ATT&CK 技术ID',
    raw_data JSON COMMENT '原始情报数据',
    first_seen TIMESTAMP NULL,
    last_seen TIMESTAMP NULL,
    source_count INT DEFAULT 1 COMMENT '被多少源同时标记',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_ioc (ioc_type, ioc_value),
    INDEX idx_status (status),
    INDEX idx_risk_level (risk_level),
    INDEX idx_source (source),
    INDEX idx_threat_score (threat_score DESC),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB;

-- 3. 威胁主体表
CREATE TABLE IF NOT EXISTS threat_actors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stix_id VARCHAR(128) UNIQUE,
    name VARCHAR(128) NOT NULL UNIQUE,
    aliases JSON COMMENT '别名列表',
    description TEXT,
    sophistication_level ENUM('none', 'minimal', 'intermediate', 'advanced', 'expert',
        'innovator', 'strategic') DEFAULT 'intermediate',
    motivation ENUM('financial', 'political', 'espionage', 'destruction', 'notoriety',
        'ideological', 'unknown') DEFAULT 'unknown',
    first_seen DATE,
    last_seen DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 4. ATT&CK 技战术表
CREATE TABLE IF NOT EXISTS attack_patterns (
    id INT AUTO_INCREMENT PRIMARY KEY,
    technique_id VARCHAR(16) NOT NULL UNIQUE COMMENT '如 T1566',
    name VARCHAR(255) NOT NULL,
    tactic VARCHAR(64) NOT NULL COMMENT '所属战术阶段',
    description TEXT,
    detection_hints TEXT COMMENT '检测建议',
    platforms JSON COMMENT '适用平台',
    data_sources JSON COMMENT '数据源',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 5. 情报源状态表
CREATE TABLE IF NOT EXISTS intel_sources (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source_name VARCHAR(64) NOT NULL UNIQUE,
    display_name VARCHAR(128),
    source_type VARCHAR(32) COMMENT 'OSINT/commercial/internal',
    url VARCHAR(512),
    last_crawl TIMESTAMP NULL,
    ioc_count INT DEFAULT 0,
    status ENUM('active', 'error', 'disabled') DEFAULT 'active',
    api_key VARCHAR(255) COMMENT 'API密钥(加密存储)',
    config JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 6. 爬取日志表
CREATE TABLE IF NOT EXISTS crawl_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source_name VARCHAR(64) NOT NULL,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP NULL,
    iocs_fetched INT DEFAULT 0,
    iocs_new INT DEFAULT 0,
    iocs_duplicate INT DEFAULT 0,
    status ENUM('running', 'success', 'failed') DEFAULT 'running',
    error_message TEXT,
    INDEX idx_source_time (source_name, start_time DESC)
) ENGINE=InnoDB;

-- 7. 操作审计日志表
CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    username VARCHAR(50),
    action VARCHAR(64) NOT NULL,
    target VARCHAR(255),
    detail JSON,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user (user_id),
    INDEX idx_created (created_at DESC)
) ENGINE=InnoDB;

-- 预置管理员账号 (密码: admin123, PBKDF2-SHA256哈希)
INSERT IGNORE INTO users (username, password_hash, role)
VALUES ('admin', '$pbkdf2-sha256$29000$cY5x7r1XSun9v1cqZcyZEw$luHsdw3uH34KvmxWkYiZzpetD7c.TUJeHloq0UAAEqQ', 'admin');

-- 预置情报源
INSERT IGNORE INTO intel_sources (source_name, display_name, source_type, url, status)
VALUES
('feodo', 'Abuse.ch Feodo Tracker', 'OSINT', 'https://feodotracker.abuse.ch/downloads/ipblocklist.csv', 'active'),
('urlhaus', 'Abuse.ch URLhaus', 'OSINT', 'https://urlhaus.abuse.ch/downloads/csv_recent/', 'active'),
('threatfox', 'Abuse.ch ThreatFox', 'OSINT', 'https://threatfox.abuse.ch/export/json/recent/', 'active'),
('alienvault_otx', 'AlienVault OTX', 'OSINT', 'https://otx.alienvault.com/api/v1/pulses/subscribed?limit=20', 'active');
