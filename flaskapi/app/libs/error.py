#!/usr/bin/env python3
#-*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2020/3/6 10:22

from flask import request, json
from werkzeug.exceptions import HTTPException

__author__ = '七月'


class APIException(HTTPException):
    code = 500
    msg = '未知错误!'
    error_code = 999

    def __init__(self, msg=None, code=None, error_code=None,
                 headers=None):
        if code:
            self.code = code
        if error_code:
            self.error_code = error_code
        if msg:
            self.msg = msg
        super(APIException, self).__init__(msg, None)

    def get_body(self, environ=None):
        body = dict(
            msg=self.msg,
            error_code=self.error_code,
            request=request.method + ' ' + self.get_url_no_param()  #返回请求URL
        )
        text = json.dumps(body)#字典转json
        return text

#返回json格式
    def get_headers(self, environ=None):
        """Get a list of headers."""
        return [('Content-Type', 'application/json')]

    @staticmethod
    def get_url_no_param():
        full_path = str(request.full_path)
        main_path = full_path.split('?')
        return main_path[0]