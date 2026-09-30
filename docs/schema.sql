-- ============================================================================
-- 中医药智能问诊与学习平台 —— 数据库建表脚本 (DDL)
-- 导出日期：2026-09-30
-- 数据库：MySQL 8.4.11  ·  库名 tcm_db  ·  字符集 utf8mb4
-- 来源：从运行中的数据库执行 SHOW CREATE TABLE 导出（与线上结构完全一致）
--
-- ⚠️  危险提示：本脚本含 DROP TABLE，会删除同名表及其全部数据！
--     请仅在【空库】或【确认可清空】的环境执行，切勿对着生产库运行。
--
-- 说明：本项目平时不依赖此脚本建表 —— 后端启动时 SQLAlchemy 的
--       Base.metadata.create_all() 会自动创建缺失的表。本脚本用于：
--       1) 手工部署 / 换环境时一次性建库建表
--       2) 论文「数据库设计」章附录、答辩材料
-- 用法：mysql -u root -p < schema.sql
-- ============================================================================

CREATE DATABASE IF NOT EXISTS `tcm_db`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;
USE `tcm_db`;

-- 建表期间关闭外键检查：表按字母序排列，而外键存在相互依赖
-- （如 chat_messages → chat_sessions、chat_sessions → users），
--  不关闭会因「被引用的表尚未创建」而报 errno 1824。
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------------------------------------------------------
-- 表：chat_messages
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS `chat_messages`;
CREATE TABLE `chat_messages` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '消息ID',
  `session_id` int NOT NULL COMMENT '关联的会话ID',
  `sender` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '发送方 (''user'' 或 ''assistant'')',
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '对话文本（最终中医诊断或回答）',
  `reasoning_content` text COLLATE utf8mb4_unicode_ci COMMENT 'DeepSeek 的深度思考过程 (Thinking Process)',
  `created_at` datetime NOT NULL DEFAULT (now()) COMMENT '发送时间',
  PRIMARY KEY (`id`),
  KEY `session_id` (`session_id`),
  CONSTRAINT `chat_messages_ibfk_1` FOREIGN KEY (`session_id`) REFERENCES `chat_sessions` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 表：chat_sessions
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS `chat_sessions`;
CREATE TABLE `chat_sessions` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '会话ID',
  `user_id` int NOT NULL COMMENT '关联的学生ID',
  `title` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '会话标题（如''咳嗽伴畏寒问诊''）',
  `created_at` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `chat_sessions_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 表：favorites
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS `favorites`;
CREATE TABLE `favorites` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '收藏ID',
  `user_id` int NOT NULL COMMENT '关联的学生ID',
  `item_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '收藏对象类型: herb/formula/syndrome',
  `item_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '收藏对象名（如''四君子汤''）',
  `item_id` int DEFAULT NULL COMMENT '图谱/数据库中的对象ID（可为空）',
  `created_at` datetime NOT NULL DEFAULT (now()) COMMENT '收藏时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_favorite_user_type_name` (`user_id`,`item_type`,`item_name`),
  CONSTRAINT `favorites_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 表：herbs
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS `herbs`;
CREATE TABLE `herbs` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '草药ID',
  `name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '草药名称',
  `properties` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '四气五味（如''甘，平''）',
  `meridian_entry` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '归经（如''归脾、肺、心、胃经''）',
  `functions` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '主要功效（如''补脾益气，清热解毒，祛痰止咳''）',
  `typical_formulas` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '经典含有此药的方剂（JSON格式存储，如''["四君子汤"]''）',
  `image_path` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '本地上传保存的原始图片路径',
  `image_hash` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '图片感知哈希值（用于二次识别）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 表：kg_links
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS `kg_links`;
CREATE TABLE `kg_links` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '关系唯一ID',
  `source_id` int NOT NULL COMMENT '源节点ID',
  `target_id` int NOT NULL COMMENT '目标节点ID',
  `relation_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '关系描述（如''表现为''、''对应中药''、''组成药方''）',
  PRIMARY KEY (`id`),
  KEY `source_id` (`source_id`),
  KEY `target_id` (`target_id`),
  CONSTRAINT `kg_links_ibfk_1` FOREIGN KEY (`source_id`) REFERENCES `kg_nodes` (`id`),
  CONSTRAINT `kg_links_ibfk_2` FOREIGN KEY (`target_id`) REFERENCES `kg_nodes` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=457 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 表：kg_nodes
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS `kg_nodes`;
CREATE TABLE `kg_nodes` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '节点唯一ID',
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点名（如''人参''、''脾虚证''、''四君子汤''）',
  `label` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点类型: ''disease''(疾病), ''symptom''(症状), ''herb''(中药), ''formula''(药方)',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=319 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 表：learning_traces
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS `learning_traces`;
CREATE TABLE `learning_traces` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '轨迹ID',
  `user_id` int DEFAULT NULL COMMENT '关联用户ID（未登录操作可为空，仍计入全局统计）',
  `action` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '行为类型: consult/diagnose/recognize/favorite',
  `target_type` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '对象类型（如 syndrome/herb/formula）',
  `target` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '对象名（如证型/草药名）',
  `created_at` datetime NOT NULL DEFAULT (now()) COMMENT '发生时间',
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `ix_learning_traces_created_at` (`created_at`),
  CONSTRAINT `learning_traces_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 表：users
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '用户唯一ID',
  `username` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户名（学号/邮箱）',
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '加密后的密码',
  `created_at` datetime NOT NULL DEFAULT (now()) COMMENT '注册时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;

-- 建表完成：共 8 张表（users / chat_sessions / chat_messages / herbs /
--                     kg_nodes / kg_links / favorites / learning_traces）
-- 后续需灌入静态知识数据：
--     cd backend && python seed.py && python seed_kg.py
