#!/usr/bin/env python3
#-*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2025/5/14 10:13
import os
from app import create_app
from app.config.setting import get_database_password

# 设置开发环境
os.environ['FLASK_ENV'] = 'development'

# 开发环境配置
dev_config = {
    'DEBUG': True,
    'DATABASE_CONFIG': {
        'host': '127.0.0.1',
        'port': 5432,
        'user': 'postgres',
        'password': get_database_password(),
        'database': 'course_ideology_resources',
    },
    'REDIS_CONFIG': {
        'host': '127.0.0.1',
        'port': 6379,
        'db': 0
    }
}

app = create_app(config_overrides=dev_config)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
