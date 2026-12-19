#!/usr/bin/env python3
# -*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2020/3/6 10:44

from flask import g, request, current_app
from flask_httpauth import HTTPBasicAuth
from app.libs.error_code import AuthFailed, Forbidden
from app.libs.scope import is_in_scope
from app.libs.sqlhelper import SQLHelper
from authlib.jose import jwt
from authlib.jose.errors import ExpiredTokenError, InvalidTokenError, JoseError

auth = HTTPBasicAuth()
ALLOWED_ROLES = ('Admin', 'Party', 'Ideological', 'Headman', 'Student')


@auth.verify_password
def verify_password(token, password):
    data = verify_auth_token(token)
    if not data:
        return False
    return True


def verify_auth_token(token):
    """
    验证认证令牌。

    校验内容包括：签名、声明有效期、用户是否仍存在、token_version 是否一致、
    当前数据库中的角色是否仍然有效，以及角色对目标接口的模块权限。
    """
    if not token:
        raise AuthFailed(msg='令牌不能为空', error_code=1002)

    try:
        claims = jwt.decode(token, current_app.config['SECRET_KEY'])
        claims.validate()
    except ExpiredTokenError:
        current_app.logger.warning(f'令牌过期: {token[:10]}...')
        raise AuthFailed(msg='令牌已过期', error_code=1003)
    except (InvalidTokenError, JoseError, ValueError) as e:
        current_app.logger.error(f'令牌无效: {str(e)}')
        raise AuthFailed(msg='令牌无效', error_code=1002)
    except Exception as e:
        current_app.logger.error(f'令牌解析异常: {str(e)}')
        raise AuthFailed(msg='令牌验证失败', error_code=1002)

    if not claims or not isinstance(claims, dict):
        raise AuthFailed(msg='令牌数据无效', error_code=1002)
    for field in ('role', 'uid', 'token_version', 'exp'):
        if field not in claims:
            raise AuthFailed(msg=f'令牌缺少必要字段: {field}', error_code=1002)

    try:
        uid = int(claims.get('uid'))
        token_version = int(claims.get('token_version'))
    except (TypeError, ValueError):
        raise AuthFailed(msg='令牌数据无效', error_code=1002)

    try:
        user = SQLHelper.Fetchonedict(
            """
            SELECT id, username, role, realname, department,
                   COALESCE(token_version, 0) AS token_version
            FROM users WHERE id = %s;
            """,
            uid,
        )
    except Exception as e:
        current_app.logger.error(f'令牌用户校验失败: {str(e)}')
        raise AuthFailed(msg='令牌验证失败', error_code=1002)

    if not user or not isinstance(user, dict):
        raise AuthFailed(msg='用户不存在或已被删除', error_code=1002)
    if token_version != int(user.get('token_version') or 0):
        raise AuthFailed(msg='令牌已失效，请重新登录', error_code=1002)

    role = user.get('role')
    if role not in ALLOWED_ROLES:
        current_app.logger.warning(f'用户角色无效: {role}')
        raise AuthFailed(msg='用户角色无效', error_code=1002)

    # 使用数据库中的最新用户信息覆盖令牌中的快照字段，避免角色变更后仍沿用旧权限
    g.user = {
        'uid': user['id'],
        'username': user['username'],
        'role': role,
        'realname': user.get('realname') or '',
        'department': user.get('department') or '',
        'token_version': int(user.get('token_version') or 0),
        'exp': claims.get('exp'),
    }

    try:
        allow = is_in_scope(role, request.endpoint)
    except Exception:
        allow = False
    if not allow:
        current_app.logger.warning(f'权限验证失败: 用户角色 {role} 尝试访问 {request.endpoint}')
        raise Forbidden()
    return g.user


def get_optional_auth_user():
    """公开接口中可选识别已登录管理员；无效、过期或未登录时返回 None。"""
    authorization = request.headers.get('Authorization') or ''
    if not authorization.lower().startswith('basic '):
        return None
    try:
        import base64
        encoded = authorization.split(None, 1)[1].strip()
        decoded = base64.b64decode(encoded).decode('utf-8')
        token = decoded.split(':', 1)[0]
        if not token:
            return None
        return verify_auth_token(token)
    except Exception:
        return None
