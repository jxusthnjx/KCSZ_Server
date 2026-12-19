#!/usr/bin/env python3
# -*- coding:utf-8 -*-
"""后台接口的细粒度角色与部门数据范围校验。"""

from functools import wraps
from flask import g, jsonify


ADMIN_ROLES = ('Admin', 'Ideological')
REVIEW_ROLES = ('Admin', 'Party', 'Ideological', 'Headman')


def roles_required(*roles):
    """要求 g.user 存在且角色在允许列表内，需放在 @auth.login_required 之下。"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = g.get('user') or {}
            if not user.get('uid'):
                return jsonify({'code': 401, 'msg': '请先登录'})
            if user.get('role') not in roles:
                return jsonify({'code': 403, 'msg': '无权限执行此操作'})
            return func(*args, **kwargs)
        return wrapper
    return decorator


def can_access_department(department, roles=REVIEW_ROLES):
    """校验当前用户是否可访问指定部门的数据。

    Admin/Party/Ideological 可访问全部部门；Headman 只能访问本部门数据。
    """
    user = g.get('user') or {}
    role = user.get('role')
    if role not in roles:
        return False
    if role == 'Headman':
        return bool(department) and department == user.get('department')
    return True
