-- Run: mariadb -h 127.0.0.1 -u forum_user -pforum_pass < db/schema.sql
CREATE DATABASE IF NOT EXISTS hot_takes
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hot_takes;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS notification_settings;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS topic_members;
DROP TABLE IF EXISTS reply_votes;
DROP TABLE IF EXISTS replies;
DROP TABLE IF EXISTS tag_requests;
DROP TABLE IF EXISTS topic_tags;
DROP TABLE IF EXISTS tags;
DROP TABLE IF EXISTS topics;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;



CREATE TABLE users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    first_name    VARCHAR(32)  NOT NULL,
    last_name     VARCHAR(32)  NOT NULL,
    email         VARCHAR(255) NOT NULL UNIQUE,
    username      VARCHAR(16)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    is_blocked    BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_users_first_name CHECK (CHAR_LENGTH(first_name) BETWEEN 2 AND 32),
    CONSTRAINT chk_users_last_name  CHECK (CHAR_LENGTH(last_name)  BETWEEN 2 AND 32),
    CONSTRAINT chk_users_username   CHECK (CHAR_LENGTH(username)   BETWEEN 2 AND 16)
);


CREATE TABLE categories (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(32) NOT NULL UNIQUE
);



CREATE TABLE topics (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    author_id     INT          NOT NULL,
    category_id   INT          NOT NULL,
    title         VARCHAR(128) NOT NULL,
    content       TEXT         NOT NULL,
    is_locked     BOOLEAN      NOT NULL DEFAULT FALSE,
    is_private    BOOLEAN      NOT NULL DEFAULT FALSE,
    best_reply_id INT          NULL,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME     NULL ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_topics_title   CHECK (CHAR_LENGTH(title)   BETWEEN 16 AND 128),
    CONSTRAINT chk_topics_content CHECK (CHAR_LENGTH(content) BETWEEN 32 AND 8192),
    -- Deleting a user deletes their topics
    CONSTRAINT fk_topics_author   FOREIGN KEY (author_id)   REFERENCES users(id)      ON DELETE CASCADE,
    -- A category in use can't be deleted
    CONSTRAINT fk_topics_category FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
);



CREATE TABLE replies (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    topic_id   INT      NOT NULL,
    author_id  INT      NOT NULL,
    content    TEXT     NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NULL ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_replies_content CHECK (CHAR_LENGTH(content) BETWEEN 2 AND 8192),
    CONSTRAINT fk_replies_topic  FOREIGN KEY (topic_id)  REFERENCES topics(id) ON DELETE CASCADE,
    CONSTRAINT fk_replies_author FOREIGN KEY (author_id) REFERENCES users(id)  ON DELETE CASCADE
);


ALTER TABLE topics
    ADD CONSTRAINT fk_topics_best_reply
    FOREIGN KEY (best_reply_id) REFERENCES replies(id) ON DELETE SET NULL;



CREATE TABLE reply_votes (
    user_id  INT     NOT NULL,
    reply_id INT     NOT NULL,
    is_like  BOOLEAN NOT NULL,
    PRIMARY KEY (user_id, reply_id),
    CONSTRAINT fk_votes_user  FOREIGN KEY (user_id)  REFERENCES users(id)   ON DELETE CASCADE,
    CONSTRAINT fk_votes_reply FOREIGN KEY (reply_id) REFERENCES replies(id) ON DELETE CASCADE
);



CREATE TABLE topic_members (
    topic_id INT NOT NULL,
    user_id  INT NOT NULL,
    added_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (topic_id, user_id),
    CONSTRAINT fk_members_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
    CONSTRAINT fk_members_user  FOREIGN KEY (user_id)  REFERENCES users(id)  ON DELETE CASCADE
);



CREATE TABLE notifications (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT          NOT NULL,
    type       ENUM('reply', 'report', 'message') NOT NULL,
    message    VARCHAR(255) NOT NULL,
    link       VARCHAR(255) NOT NULL,
    is_read    BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_notifications_user_read (user_id, is_read),
    CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE notification_settings (
    user_id              INT     PRIMARY KEY,
    notify_own_topics    BOOLEAN NOT NULL DEFAULT TRUE,
    notify_joined_topics BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT fk_notification_settings_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- One table for every kind of report (topic, reply or user).
-- target_id is not a foreign key because it points to a different table depending on target_type;
-- snapshot keeps a copy of the reported text, so the admin still sees it if the content gets deleted.
CREATE TABLE reports
(
    id               INT AUTO_INCREMENT PRIMARY KEY,
    reporter_id      INT          NOT NULL,
    target_type      ENUM('topic', 'reply', 'user') NOT NULL,
    target_id        INT          NOT NULL,
    reported_user_id INT          NOT NULL,
    reason           ENUM('spam', 'offensive', 'harassment', 'off_topic', 'other') NOT NULL,
    comment          VARCHAR(500) NOT NULL DEFAULT '',
    snapshot         VARCHAR(500) NOT NULL,
    link             VARCHAR(255) NOT NULL DEFAULT '',
    status           ENUM('open', 'resolved') NOT NULL DEFAULT 'open',
    action           ENUM('dismissed', 'deleted', 'locked', 'blocked') NULL,
    resolved_by      INT NULL,
    created_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at      DATETIME NULL,
    INDEX            idx_reports_status_created (status, created_at),
    CONSTRAINT fk_reports_reporter FOREIGN KEY (reporter_id) REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT fk_reports_reported_user FOREIGN KEY (reported_user_id) REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT fk_reports_resolved_by FOREIGN KEY (resolved_by) REFERENCES users (id) ON DELETE SET NULL
);

CREATE TABLE tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(16) NOT NULL UNIQUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_tags_name_length
        CHECK (CHAR_LENGTH(name) BETWEEN 3 AND 16)
);

CREATE TABLE topic_tags (
    topic_id INT NOT NULL,
    tag_id INT NOT NULL,
    PRIMARY KEY (topic_id, tag_id),
    CONSTRAINT fk_topic_tags_topic
        FOREIGN KEY (topic_id) REFERENCES topics(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_topic_tags_tag
        FOREIGN KEY (tag_id) REFERENCES tags(id)
        ON DELETE CASCADE
);

CREATE TABLE tag_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(16) NOT NULL,
    requested_by INT NOT NULL,
    status ENUM('pending', 'approved', 'rejected')
        NOT NULL DEFAULT 'pending',
    reviewed_by INT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reviewed_at DATETIME NULL,
    CONSTRAINT chk_tag_requests_name_length
        CHECK (CHAR_LENGTH(name) BETWEEN 3 AND 16),
    CONSTRAINT fk_tag_requests_user
        FOREIGN KEY (requested_by) REFERENCES users(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_tag_requests_reviewer
        FOREIGN KEY (reviewed_by) REFERENCES users(id)
        ON DELETE SET NULL
);