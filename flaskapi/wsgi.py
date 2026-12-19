#!/usr/bin/env python3
#-*- coding:utf-8 -*-
import os
from waitress import serve
from app import create_app
from app.config.setting import get_database_password

# 设置生产环境
os.environ['FLASK_ENV'] = 'production'
# 生产环境配置
prod_config = {
    'DEBUG': False,
    'TESTING': False,
    'DATABASE_CONFIG': {
        'host': '127.0.0.1',
        'port': 5432,
        'user': 'postgres',
        'password': get_database_password(),
        'database': 'course_ideology_resources',
    },
    'WAITRESS_HOST': '127.0.0.1',
    'WAITRESS_PORT': 5000,
    'WAITRESS_THREADS': 16,
}

# 创建生产环境的应用实例
app = create_app(config_overrides=prod_config)

if __name__ == '__main__':
    # 从应用配置中获取 Waitress 参数
    host = app.config.get('WAITRESS_HOST', '0.0.0.0')
    port = app.config.get('WAITRESS_PORT', 5000)
    threads = app.config.get('WAITRESS_THREADS', 16)

    # 使用 waitress 启动生产服务器
    serve(
        app,
        host=host,
        port=port,
        threads=threads,
        url_scheme='http',
        channel_timeout=75,
        cleanup_interval=30,
        max_request_header_size=262144,
        max_request_body_size=2147483648,
        clear_untrusted_proxy_headers=True,
        trusted_proxy=os.environ.get('KCSZ_TRUSTED_PROXY', '127.0.0.1'),
        trusted_proxy_count=1,
        trusted_proxy_headers={'x-forwarded-for', 'x-forwarded-proto'},
        log_socket_errors=True,
        asyncore_use_poll=True
    )
