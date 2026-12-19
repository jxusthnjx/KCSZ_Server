-- 在线投稿功能开关：单例配置表，默认关闭
BEGIN;

CREATE TABLE IF NOT EXISTS site_settings (
    id SMALLINT PRIMARY KEY DEFAULT 1,
    submission_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by INTEGER,
    CONSTRAINT chk_site_settings_singleton CHECK (id = 1)
);

INSERT INTO site_settings (id, submission_enabled)
VALUES (1, FALSE)
ON CONFLICT (id) DO NOTHING;

COMMIT;
