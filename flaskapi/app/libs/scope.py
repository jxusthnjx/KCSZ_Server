#!/usr/bin/env python3
#-*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2020/3/6 10:26
#观看视频8-10至8-15
class Scope:
    allow_api = []
    allow_module = []
    forbidden = []

    def __add__(self, other):#用__可以实现+运算符重载
        self.allow_api = self.allow_api + other.allow_api
        self.allow_api = list(set(self.allow_api))#去除重复值
        # 运算符重载

        self.allow_module = self.allow_module + \
                            other.allow_module
        self.allow_module = list(set(self.allow_module))

        self.forbidden = self.forbidden + other.forbidden
        self.forbidden = list(set(self.forbidden))

        return self



#管理员
class Admin(Scope):#继承Scope类
    # allow_api = ['v1.user+super_get_user',
    #              'v1.user+super_delete_user']
    allow_module = ['v1.user','v1.manage','v1.counts','v1.news','v1.movie']

    def __init__(self):
        # 排除
        pass
        #self + Teacher()+Student()#继承其它scope的配置
        #print(self.allow_module)

#党办
class Party(Scope):#继承Scope类
    # allow_api = ['v1.user+super_get_user',
    #              'v1.user+super_delete_user']
    allow_module = ['v1.user','v1.manage','v1.counts','v1.news','v1.movie']

    def __init__(self):
        # 排除
        pass
        #self + Teacher()+Student()#继承其它scope的配置
        #print(self.allow_module)

#思政
class Ideological(Scope):
    # allow_api = ['v1.user+super_get_user',
    #              'v1.user+super_delete_user']
    allow_module = ['v1.user','v1.manage','v1.counts','v1.news','v1.movie']

    def __init__(self):
        # 排除
        pass
        # self + UserScope()

#组长
class Headman(Scope):#继承Scope类
    # allow_api = ['v1.user+super_get_user',
    #              'v1.user+super_delete_user']
    allow_module = ['v1.user','v1.manage','v1.counts','v1.news','v1.movie']
    forbidden = []

    def __init__(self):
        # 排除
        pass
        #self + Teacher()+Student()#继承其它scope的配置
        #print(self.allow_module)


#普通
class Student(Scope):
    allow_module = []

    def __init__(self):
        pass
        #self + Teacher()
    # allow_api = ['v1.user+get_user', 'v1.user+delete_user']


def is_in_scope(scope, endpoint):
    scope = globals()[scope]()#找到scope对应的变量,相当于反射,它获取上面所有类(student,teacher等),字典.这段代码是将scope字符串变成对象

    splits = endpoint.split('+')#分割模块和视图函数,看redprint.py
    red_name = splits[0]
    if endpoint in scope.forbidden:
        return False
    if endpoint in scope.allow_api:
        return True
    if red_name in scope.allow_module:
        return True
    else:
        return False