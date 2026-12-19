-- 为 JWT 增加可失效机制：修改密码或手动递增 token_version 后旧令牌立即失效
BEGIN;

ALTER TABLE users
    ADD COLUMN IF NOT EXISTS token_version INTEGER NOT NULL DEFAULT 0;

COMMIT;
