#!/usr/bin/env python3
# -*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2025/5/14 10:30
from io import BytesIO
import uuid
import time
import re
import psycopg2.extras
from app.libs.redprint import Redprint
from flask import jsonify, request, g, current_app,make_response
from app.libs.token_auth import auth
from werkzeug.security import generate_password_hash, check_password_hash
from app.libs.sqlhelper import SQLHelper
from app.libs.captcha import Captcha
from authlib.jose import jwt
from app.libs.utils import get_client_ip

api = Redprint('user')


def _is_strong_password(password):
    """后台账号密码最低要求：8-64 位，同时包含字母和数字。"""
    if not isinstance(password, str) or not 8 <= len(password) <= 64:
        return False
    return bool(re.search(r'[A-Za-z]', password) and re.search(r'\d', password))


@api.route('/getcaptcha',methods=['GET'])
def getcaptcha():
    """
    获取验证码,无权限
    ---
    tags:
      - 用户模块
    responses:
      200:
        description: 服务器返回验证码图片,并在Redis中存储验证码答案,有效期5分钟
      500:
        description: 服务器内部错误
    """
    try:
        # 生成验证码
        text, image = Captcha.gen_graph_captcha()
        
        # 生成唯一标识
        captcha_id = str(uuid.uuid4())
        session_key = f"captcha:{captcha_id}"

        # 获取Redis客户端
        redis_client = current_app.extensions.get('redis')
        if not redis_client:
            current_app.logger.error(f"[user][getcaptcha]Redis客户端未初始化,IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '服务器内部错误'})

        # 将验证码文本存入Redis，设置5分钟过期
        redis_client.set(session_key, text, ex=300)
            
        # 转换图片为二进制
        out = BytesIO()
        image.save(out, format='PNG')
        out.seek(0)
        
        # 构造响应
        # 构造响应
        resp = make_response(out.read())
        resp.content_type = 'image/png'
        resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        resp.headers['Pragma'] = 'no-cache' 
        resp.headers['Expires'] = '0'
        # 修改header名称,避免自动转换
        resp.headers.set('x-captcha-id', captcha_id)
        # 允许前端访问该header
        resp.headers['Access-Control-Expose-Headers'] = 'X-Captcha-Id'
        
        return resp
        
    except Exception as e:
        current_app.logger.error(f"[user][getcaptcha]生成验证码失败: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '生成验证码失败,请重试'
        })


@api.route('/checkcaptcha', methods=['POST'])
def checkcaptcha():
    """
    检查验证码
    ---
    tags:
      - 用户模块
    parameters:
      - name: parameters
        in: body
        type: object
        required: true
        description: 验证码参数
        schema:
          properties:
            captcha_id:
              type: string
              description: 验证码ID
            captcha_text:
              type: string
              description: 用户输入的验证码文本
    responses:
      200:
        description: 验证码正确
      400:
        description: 验证码错误或已过期
      500:
        description: 服务器内部错误
    """
    try:
        # 获取并验证请求数据
        data = request.get_json()
        if not data or 'captcha_id' not in data or 'captcha_text' not in data:
            return jsonify({'code': 400, 'msg': '缺少必要的验证参数'})

        # 获取Redis客户端
        redis_client = current_app.extensions.get('redis')
        if not redis_client:
            current_app.logger.error(f"[user][checkcaptcha]Redis客户端未初始化,IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '服务器内部错误'})
        
        # 从Redis获取验证码
        session_key = f"captcha:{data['captcha_id']}"
        stored_text = redis_client.get(session_key)

        if not stored_text:
            return jsonify({'code': 400, 'msg': '验证码已过期或不存在'})

        # 验证码比对(不区分大小写)
        if data['captcha_text'].lower() == stored_text.lower():
            # 验证成功后删除该验证码
            redis_client.delete(session_key)
            return jsonify({'code': 200, 'msg': '验证码正确'})
        else:
            return jsonify({'code': 400, 'msg': '验证码错误'})

    except Exception as e:
        current_app.logger.error(f"[user][checkcaptcha]验证码校验失败: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})

  

@api.route('/login', methods=['POST'])
def login():
    """
    用户登录,无权限
    ---
    tags:
      - 用户模块
    parameters:
      - name: parameters
        in: body
        type: object
        required: true
        description: 登录参数
        schema:
          properties:
            username:
              type: string
              description: 用户名
            password:
              type: string 
              description: 密码
            captcha_id:
              type: string
              description: 验证码ID
            captcha_text:
              type: string
              description: 验证码文本
    responses:
      200:
        description: 登录成功,返回token
      400:
        description: 参数错误或验证失败
      401:
        description: 用户名或密码错误
      403:
        description: 验证码错误或过期
      500:
        description: 服务器内部错误
    """
    try:
        # 获取并验证请求数据
        data = request.get_json()
        if not data or not isinstance(data, dict):
            current_app.logger.warning(f"[user][login]登录失败：无效的请求数据，IP：{get_client_ip()}")
            return jsonify({'code': 400, 'msg': '无效的请求数据'})
        required_fields = ['username', 'password', 'captcha_id', 'captcha_text']
        if not all(field in data for field in required_fields):
            current_app.logger.warning(f"[user][login]登录失败：缺少必要参数，IP：{get_client_ip()}")
            return jsonify({'code': 400, 'msg': '缺少必要的登录参数'})

        # 验证码校验
        captcha_id = data['captcha_id']
        captcha_text = data['captcha_text']

        redis_client = current_app.extensions.get('redis')
        if not redis_client:
            current_app.logger.error(f"[user][login]Redis客户端未初始化,IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '服务器内部错误'})
        
        session_key = f"captcha:{captcha_id}"
        stored_text = redis_client.get(session_key)
        
        if not stored_text:
            current_app.logger.warning(f"[user][login]登录失败：验证码已过期或不存在，用户名：{data.get('username')}，IP：{get_client_ip()}")
            return jsonify({'code': 403, 'msg': '验证码已过期或不存在'})

        if captcha_text.lower() != stored_text.lower():
            current_app.logger.warning(f"[user][login]登录失败：验证码错误，用户名：{data.get('username')}，IP：{get_client_ip()}")
            return jsonify({'code': 403, 'msg': '验证码错误'})

        # 清除已使用的验证码
        redis_client.delete(session_key)


        # 查询用户
        usersql = "select * from users where username = %s;"
        user = SQLHelper.Fetchonedict(usersql, data['username'])
        
        if not user:
            current_app.logger.warning(f"[user][login]登录失败：用户名不存在，用户名：{data.get('username')}，IP：{get_client_ip()}")
            return jsonify({'code': 401, 'msg': '用户名或密码错误'})

        # 密码验证
        if not check_password_hash(user['password'], data['password']):
            current_app.logger.warning(f"[user][login]登录失败：密码错误，用户名：{data.get('username')}，IP：{get_client_ip()}")
            return jsonify({'code': 401, 'msg': '用户名或密码错误'})

        # 生成token
        header = {'alg': 'HS256'}
        payload = {
            'uid': user['id'],
            'username': user['username'],
            'role': user['role'],
            'realname': user['realname'],
            'department': user['department'],
            'token_version': int(user.get('token_version') or 0),
            'exp': int(time.time()) + int(current_app.config['TOKEN_EXPIRATION']),
        }
        
        token = jwt.encode(header, payload, current_app.config['SECRET_KEY'])
        try:
            current_app.logger.info(f"[user][login]用户登录成功：用户名：{user['username']}，角色：{user['role']}，部门：{user['department']}，IP：{get_client_ip()}")
        except Exception as e:
            current_app.logger.error(f"[user][login]记录登录日志失败: {str(e)}")
        
        return jsonify({
            'code': 200, 
            'msg': '登录成功',
            'data': {
                'token': token.decode('utf-8'),
                'username': user['username'],
                'role': user['role'],
                'realname': user['realname'],
                'department': user['department']
            }
        })

    except Exception as e:
        current_app.logger.error(f"[user][login]登录异常: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})


@api.route('/changepassword', methods=['POST'])
@auth.login_required
def changepassword():
    """
    修改用户密码
    ---
    tags:
      - 用户模块
    parameters:
      - name: parameters
        in: body
        type: string
        required: true
        description: 原始密码和新密码
        schema:
          properties:
            originalpassword:
              type: string
              description: 原始密码
              example: "123456"
            newpassword:
              type: string
              description: 新密码
              example: "abc2020"
    security:
      - basicAuth: []
    responses:
      200:
        description: 修改密码成功
      400:
        description: 参数错误
      401:
        description: 原始密码错误
      500:
        description: 服务器内部错误
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data or 'originalpassword' not in data or 'newpassword' not in data:
            return jsonify({'code': 400, 'msg': '参数错误'})

        # 密码强度校验
        if not isinstance(data['newpassword'], str) or not _is_strong_password(data['newpassword']):
            return jsonify({'code': 400, 'msg': '新密码需为8-64位，且同时包含字母和数字'})

        # 获取用户原密码
        sql = "select password from users where username = %s;"
        row = SQLHelper.Fetchonedict(sql, g.user['username'])
        if not row:
            return jsonify({'code': 404, 'msg': '用户不存在'})

        # 验证原密码
        if not check_password_hash(row['password'], data['originalpassword']):
            current_app.logger.warning(f"[user][changepassword]用户 {g.user['username']} 输入原始密码错误，IP：{get_client_ip()}")
            return jsonify({'code': 401, 'msg': '原始密码错误'})

        # 生成新密码哈希
        new_password_hash = generate_password_hash(data['newpassword'])

        # 更新密码
        update_sql = (
            "update users set password = %s, "
            "token_version = COALESCE(token_version, 0) + 1 "
            "where username = %s;"
        )
        conn, cursor = SQLHelper.open()
        try:
            cursor.execute(update_sql, (new_password_hash, g.user['username']))
            conn.commit()
            current_app.logger.info(f"[user][changepassword]用户 {g.user['username']} 修改密码成功，IP：{get_client_ip()}")
            return jsonify({'code': 200, 'msg': '修改密码成功'})
        except psycopg2.Error as e:
            conn.rollback()
            current_app.logger.error(f"[user][changepassword]修改密码失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '修改密码失败'})
        finally:
            SQLHelper.close(conn, cursor)

    except Exception as e:
        current_app.logger.error(f"[user][changepassword]修改密码时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})


@api.route('/getuserinfo', methods=['GET'])
@auth.login_required
def getuserinfo():
    """
    获取用户信息
    ---
    tags:
      - 用户模块
    security:
      - basicAuth: []
    responses:
      200:
        description: 返回该用户的信息
      404:
        description: 用户不存在
      500:
        description: 服务器内部错误
    """
    try:
        # 参数校验
        if not g.user or 'username' not in g.user:
            return jsonify({"code": 400, "msg": "无效的用户信息"})

        # 查询用户信息
        sql = "SELECT username, realname, role, department FROM users WHERE username = %s;"
        result = SQLHelper.Fetchonedict(sql, g.user['username'])        
        if result is None:
            return jsonify({"code": 404, "msg": "用户不存在"})
        
        return jsonify({
            "code": 200,
            "msg": "获取用户信息成功",
            "data": {
                "username": result['username'],
                "realname": result['realname'],
                "role": result['role'],
                "department": result['department']
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"[user][getuserinfo]获取用户信息时发生错误: {str(e)}, 用户: {g.user.get('username', 'unknown')}, IP: {get_client_ip()}")
        return jsonify({"code": 500, "msg": "服务器内部错误"})


@api.route('/getuserscope', methods=['GET'])
@auth.login_required
def getuserscope():
    """
    获取用户角色
    ---
    tags:
      - 用户模块
    security:
      - basicAuth: []
    responses:
      200:
        description: 返回该用户的信息
      400:
        description: 无效的用户信息
      500:
        description: 服务器内部错误
    """
    try:
        # 参数校验
        if not g.user or 'role' not in g.user or 'department' not in g.user:
            return jsonify({"code": 400, "msg": "无效的用户信息"})
            
        
        return jsonify({
            "code": 200,
            "msg": "获取用户角色成功",
            "role": g.user['role'],
            "department": g.user['department']
        })
        
    except Exception as e:
        current_app.logger.error(f"[user][getuserscope]获取用户角色时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({"code": 500, "msg": "服务器内部错误"})


@api.route('/deluser',methods=['DELETE'])
@auth.login_required
def deluser():
    """
    删除用户
    ---
    tags:
      - 用户模块
    parameters:
      - name: parameters
        in: body
        type: object
        required: true
        description: 根据用户名删除用户记录，谨慎操作。
        schema:
          properties:
            username:
              type: string
              description: 用户名
              example: "12021"
    security:
      - basicAuth: []
    responses:
      200:
        description: 修改成功返回msg:ok
      400:
        description: 参数错误
      403:
        description: 无权限删除
      500:
        description: 服务器内部错误
    """
    try:
        # 获取并验证请求数据
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})
            
        if 'username' not in data:
            return jsonify({'code': 400, 'msg': '缺少用户名参数'})
            
        username = data['username']
        
        # 检查是否为超级管理员
        if g.user.get('role') != 'Admin' and g.user.get('role') != 'Ideological':
            current_app.logger.warning(f"[user][deluser]用户 {g.user.get('username')} 尝试删除用户 {username} 但无权限,IP:{get_client_ip()}")
            return jsonify({'code': 403, 'msg': '无权限执行此操作'})
            
        # 检查用户是否存在
        check_sql = "SELECT username, role FROM users WHERE username = %s"
        user = SQLHelper.Fetchonedict(check_sql, username)
        if not user:
            return jsonify({'code': 400, 'msg': '用户不存在'})
            
        # 不允许删除自己
        if username == g.user.get('username'):
            return jsonify({'code': 400, 'msg': '不能删除当前登录用户'})

        # Ideological 无权删除系统管理员账号
        if g.user.get('role') != 'Admin' and user.get('role') == 'Admin':
            return jsonify({'code': 403, 'msg': '无权限删除系统管理员账号'})
            
        # 执行删除操作
        delete_sql = "DELETE FROM users WHERE username = %s"
        SQLHelper.Execute(delete_sql, username)
        
        # 记录操作日志
        current_app.logger.info(f"[user][deluser]用户 {g.user.get('username')} 删除了用户 {username},IP:{get_client_ip()}")
        
        return jsonify({'code': 200, 'msg': 'ok'})
        
    except Exception as e:
        current_app.logger.error(f"[user][deluser]删除用户时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})


@api.route('/adduser',methods=['POST'])
@auth.login_required
def adduser():
    """
    添加用户
    ---
    tags:
      - 用户模块
    parameters:
      - name: parameters
        in: body
        type: string
        required: true
        description: 用户信息,见example
        schema:
          properties:
            username:
              type: string
              description: 用户名
              example: "zhangsan"
            password:
              type: string
              description: 密码,明文
              example: "abc2020"
            realname:
              type: string
              description: 真实姓名
              example: "张三"
            department:
              type: string
              description: 部门
              example: "计算机"
            role:
              type: string
              description: 用户角色
              example: "Headman"
    security:
      - basicAuth: []
    responses:
      200:
        description: 成功返回msg:ok
      400:
        description: 参数错误
      403:
        description: 无权限添加用户
      500:
        description: 服务器内部错误
    """
    try:
        # 获取并验证请求数据
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})
        
        # 检查是否有权限添加用户
        if g.user.get('role') != 'Admin' and g.user.get('role') != 'Ideological':
            current_app.logger.warning(f"[user][adduser]用户 {g.user.get('username')} 尝试添加用户但无权限,IP:{get_client_ip()}")
            return jsonify({'code': 403, 'msg': '无权限执行此操作'})

        # 校验必填字段与可创建角色范围，禁止通过接口直接创建 Admin
        required_fields = ('username', 'password', 'realname', 'department', 'role')
        if any(not isinstance(data.get(field), str) or not data.get(field, '').strip() for field in required_fields):
            return jsonify({'code': 400, 'msg': '缺少必要的用户信息'})

        allowed_roles = ['Headman', 'Ideological', 'Party']
        if g.user.get('role') == 'Admin':
            allowed_roles.append('Admin')
        if data['role'] not in allowed_roles:
            return jsonify({'code': 403, 'msg': '无权限创建该角色账号'})
        if not _is_strong_password(data['password']):
            return jsonify({'code': 400, 'msg': '密码需为8-64位，且同时包含字母和数字'})
            
        # 检查用户名是否已存在
        check_sql = "SELECT username FROM users WHERE username = %s"
        existing_user = SQLHelper.Fetchonedict(check_sql, data['username'])
        if existing_user:
            return jsonify({'code': 400, 'msg': '用户名已存在'})
            
        # 密码加密
        password = generate_password_hash(data['password'])
        
        # 执行添加用户操作
        sql = "INSERT INTO users (username, password, realname, department, role) VALUES (%s, %s, %s, %s, %s)"
        SQLHelper.Execute(sql, data['username'], password, data['realname'], data['department'], data['role'])
        
        # 记录操作日志
        current_app.logger.info(f"[user][adduser]用户 {g.user.get('username')} 添加了新用户 {data['username']},IP:{get_client_ip()}")
        
        return jsonify({'code': 200, 'msg': 'ok'})
        
    except Exception as e:
        current_app.logger.error(f"[user][adduser]添加用户时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})


@api.route('/getuserlist',methods=['GET'])
@auth.login_required
def getuserlist():
    """
    获取用户列表
    ---
    tags:
      - 用户模块
    security:
      - basicAuth: []
    responses:
      200:
        description: 返回用户列表
      500:
        description: 服务器内部错误
    """
    try:
        if g.user.get('role') != 'Admin' and g.user.get('role') != 'Ideological':
            return jsonify({'code': 403, 'msg': '无权限获取用户列表'})
        sql = "SELECT username, realname, department, role,createdate FROM users where role != 'Admin' order by createdate desc"
        result = SQLHelper.Fetchalldict(sql)
        return jsonify({'code': 200, 'msg': 'ok', 'data': result})
    except Exception as e:
        current_app.logger.error(f"[user][getuserlist]获取用户列表时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})

        
