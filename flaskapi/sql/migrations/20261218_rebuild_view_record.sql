-- 重建浏览记录表：从 article_id 复用模式改为通用浏览事件表
-- 旧表重命名为 view_record_legacy_20261218 保留备份，数据迁移到新 view_record
BEGIN;

ALTER TABLE view_record RENAME TO view_record_legacy_20261218;
ALTER TABLE view_record_legacy_20261218
    RENAME CONSTRAINT view_record_pkey TO view_record_legacy_20261218_pkey;
ALTER SEQUENCE view_record_id_seq RENAME TO view_record_legacy_20261218_id_seq;

CREATE TABLE view_record (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    event_type VARCHAR(32) NOT NULL,
    target_id UUID,
    page_path VARCHAR(500) NOT NULL,
    page_title VARCHAR(255),
    visitor_id UUID NOT NULL,
    session_id UUID,
    user_id INTEGER,
    ip INET NOT NULL,
    user_agent TEXT,
    view_date TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_view_record_event_type CHECK (
        event_type IN ('home_view', 'article_view', 'movie_play', 'menu_page_view')
    )
);

CREATE INDEX idx_view_record_view_date ON view_record (view_date DESC);
CREATE INDEX idx_view_record_event_target ON view_record (event_type, target_id, view_date DESC);
CREATE INDEX idx_view_record_visitor_page ON view_record (visitor_id, page_path, view_date DESC);

INSERT INTO view_record (
    event_type, target_id, page_path, page_title,
    visitor_id, session_id, user_id, ip, user_agent, view_date
)
SELECT
    CASE
        WHEN legacy.article_id = '访问首页' THEN 'home_view'
        ELSE 'article_view'
    END AS event_type,
    CASE
        WHEN legacy.article_id ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
            THEN legacy.article_id::uuid
        ELSE NULL
    END AS target_id,
    CASE
        WHEN legacy.article_id = '访问首页' THEN '/'
        WHEN legacy.article_id ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
            THEN '/article/' || legacy.article_id
        ELSE '/legacy/article/' || legacy.article_id
    END AS page_path,
    CASE
        WHEN legacy.article_id = '访问首页' THEN '首页'
        WHEN article.id IS NOT NULL THEN LEFT(article.title, 255)
        ELSE '历史文章浏览'
    END AS page_title,
    md5('legacy_view_record:' || legacy.ip)::uuid AS visitor_id,
    NULL::uuid AS session_id,
    NULL::integer AS user_id,
    legacy.ip::inet AS ip,
    NULL::text AS user_agent,
    legacy.view_date
FROM view_record_legacy_20261218 AS legacy
LEFT JOIN article ON article.id::text = legacy.article_id
ORDER BY legacy.id;

COMMIT;
