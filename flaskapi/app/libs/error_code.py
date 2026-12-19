#!/usr/bin/env python3
#-*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2020/3/6 10:22

from werkzeug.exceptions import HTTPException

from app.libs.error import APIException

class Success(APIException):
    code = 200
    msg = 'ok'
    error_code = 0


class DeleteSuccess(Success):
    code = 202
    error_code = 1


class ServerError(APIException):
    code = 500
    msg = 'sorry, 服务器出了点问题 (*￣︶￣)!'
    error_code = 999

class ClientTypeError(APIException):
    code = 400
    msg = '客户端类型错误'
    error_code = 1006


class ParameterException(APIException):
    code = 400
    msg = '参数无效'
    error_code = 1000


class NotFound(APIException):
    code = 404
    msg = '资源未找到'
    error_code = 1001


class AuthFailed(APIException):
    code = 401
    error_code = 1005
    msg = '授权失败'


class Forbidden(APIException):
    code = 403
    error_code = 1004
    msg = '禁止访问,没有权限'



class UserError(APIException):
    code = 200
    error_code = 2002
    msg = '用户名或密码错误'

class QueryFailed(APIException):
    code = 400
    error_code = 1007
    msg = '没有记录'

class DatabaseError(APIException):
    code = 500
    error_code = 1007
    msg = '系统内部错误，请稍后重试'
