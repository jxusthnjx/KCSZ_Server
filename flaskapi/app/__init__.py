#!/usr/bin/env python3
# -*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2025/5/14 10:11

import os
import logging
from logging.handlers import TimedRotatingFileHandler
import redis
from flask import Flask, jsonify, request
from flasgger import Swagger
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from app.libs.error import APIException
from app.libs.sqlhelper import init_db_pool

def init_redis(app):
    """初始化Redis连接"""
    redis_config = app.config.get('REDIS_CONFIG')
    if redis_config:
        pool = redis.ConnectionPool(
            host=redis_config['host'],
            port=redis_config['port'],
            db=redis_config.get('db', 0),
            decode_responses=True  # 自动解码响应，避免手动 .decode()
        )
        redis_client = redis.Redis(connection_pool=pool)
        if not hasattr(app, 'extensions'):
            app.extensions = {}
        app.extensions['redis'] = redis_client

def register_blueprints(app):
    from app.api.v1 import create_blueprint_v1
    app.register_blueprint(create_blueprint_v1(), url_prefix='/v1')

def register_extensions(app):
    """注册和初始化扩展"""
    # 初始化数据库连接池
    init_db_pool(app)
    # 初始化Redis
    init_redis(app)

    # 配置CORS：仅允许受信任的前台来源，不再使用通配符，也不允许跨域携带凭证
    cors_origins = app.config.get('CORS_ORIGINS') or []
    if cors_origins:
        CORS(app, resources={
            r"/v1/*": {
                "origins": cors_origins,
                "methods": ["GET", "POST", "DELETE", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
                "expose_headers": ["Content-Range", "X-Content-Range", "X-Captcha-Id"],
                "supports_credentials": False,
                "max_age": 600
            }
        })

    # 配置Swagger
    Swagger(app,
            template={
                "swagger":"2.0",
                "info":{
                    "title":"广东省岭南工商第一技师学院课程思政素材库开放API",
                    "version":"v1",
                    "description":"课程思政素材库资源API,开放使用."
                                  "你无需关心后端实现和数据库,只需使用你擅长的前端开发技术,即可开发课程思政素材库网站、手机APP、小程序等系统"
                                  "<p>后端使用了Token令牌验证权限,无需担心账号和资源安全问题</p>"
                },
                "consumes":[
                    "application/json",
                ],
                "produces":[
                    "application/json",
                ],
                "securityDefinitions":{'basicAuth':{'type':'basic'}}
            })

def register_error_handlers(app):
    """注册全局错误处理器"""
    @app.errorhandler(Exception)
    def framework_error(e):
        app.logger.error(f"全局异常: {str(e)}", exc_info=True)
        if isinstance(e, APIException):
            return jsonify({
                'msg': e.msg, 'error_code': e.error_code, 'request': f'{request.method} {request.path}'
            }), e.code
        if isinstance(e, HTTPException):
            return jsonify({
                'msg': e.description, 'error_code': e.code, 'request': f'{request.method} {request.path}'
            }), e.code
        else:
            msg = '对不起, 系统内部错误!' if not app.config['DEBUG'] else str(e)
            return jsonify({
                'msg': msg, 'error_code': 999, 'request': f'{request.method} {request.path}'
            }), 500

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({
            'msg': '请求的资源不存在', 'error_code': 404, 'request': f'{request.method} {request.path}'
        }), 404

def configure_logging(app):
    """配置日志记录"""
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_filename = 'app.log'
    file_handler = TimedRotatingFileHandler(
        os.path.join(log_dir, log_filename),
        when='midnight',
        interval=1,
        backupCount=7,
        encoding='utf-8'
    )
    file_handler.suffix = "%Y-%m-%d"
    formatter = logging.Formatter('[%(asctime)s] %(levelname)s in %(module)s: %(message)s')
    file_handler.setFormatter(formatter)
    
    if not app.debug:
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)

def create_app(config_overrides=None):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    static_dir = os.path.join(base_dir, 'static')
    app = Flask(__name__, static_folder=static_dir, static_url_path='/static')

    # 1. 从基础配置加载
    app.config.from_object('app.config.setting')
    
    # 2. 应用环境特定的覆盖配置
    if config_overrides:
        app.config.update(config_overrides)
    
    register_blueprints(app)
    register_extensions(app)
    register_error_handlers(app)
    configure_logging(app)

    return app
