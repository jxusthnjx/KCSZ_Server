#!/usr/bin/env python3
#-*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2020/3/6 10:39

import os
import secrets
from pathlib import Path

# 未纳入 Git 的本地密钥目录，可通过环境变量覆盖
BASE_DIR = Path(__file__).resolve().parents[2]
SECRETS_DIR = Path(os.environ.get('KCSZ_SECRETS_DIR', BASE_DIR / '.secrets'))


def _load_secret(filename, env_name, generate=False, required=True):
    """优先从环境变量读取密钥，其次从本地未入库的密钥文件读取。"""
    env_value = os.environ.get(env_name)
    if env_value and env_value.strip():
        return env_value.strip()

    secret_path = SECRETS_DIR / filename
    if secret_path.is_file():
        value = secret_path.read_text(encoding='utf-8').strip()
        if value:
            return value

    if generate:
        SECRETS_DIR.mkdir(parents=True, exist_ok=True)
        value = secrets.token_urlsafe(64)
        secret_path.write_text(value + '\n', encoding='utf-8')
        try:
            os.chmod(secret_path, 0o600)
        except OSError:
            pass
        return value

    if required:
        raise RuntimeError(
            f'缺少密钥配置：请设置环境变量 {env_name}，或在 {secret_path} 中配置。'
        )
    return ''


# token有效时间：30天
TOKEN_EXPIRATION = 30 * 24 * 3600

# API文档配置
SWAGGER = {
    "title": "岭南工商课程思政素材库开放API",
    "uiversion": 3,
}

# JWT 密钥：仅从环境变量或 .secrets/jwt_secret 读取，禁止写回源码
SECRET_KEY = _load_secret('jwt_secret', 'KCSZ_JWT_SECRET', generate=True)


def get_database_password():
    """数据库密码由部署环境或未入库的 .secrets/db_password 提供。"""
    return _load_secret('db_password', 'KCSZ_DB_PASSWORD')


def _env_list(name, default):
    raw = os.environ.get(name)
    if raw is None:
        return list(default)
    return [item.strip() for item in raw.split(',') if item.strip()]


# 仅允许这些前台来源发起跨域 API 请求；可通过 KCSZ_CORS_ORIGINS 覆盖
CORS_ORIGINS = _env_list('KCSZ_CORS_ORIGINS', [
    'http://127.0.0.1',
    'http://localhost',
    'http://127.0.0.1:8080',
    'http://localhost:8080',
])

# 仅信任这些反向代理转发的客户端地址（支持 CIDR）
TRUSTED_PROXIES = _env_list('KCSZ_TRUSTED_PROXIES', ['127.0.0.1', '::1'])


# Redis 配置
REDIS_CONFIG = {
    'host': '127.0.0.1',
    'port': 6379,
    'db': 0
}
