#!/usr/bin/env python3
#-*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2025/5/15 10:29

from flask import Blueprint
from app.api.v1 import user
from app.api.v1 import news
from app.api.v1 import manage
from app.api.v1 import counts
from app.api.v1 import movie


def create_blueprint_v1():
    bp_v1 = Blueprint('v1',__name__)

    user.api.register(bp_v1)
    news.api.register(bp_v1)
    manage.api.register(bp_v1)
    counts.api.register(bp_v1)
    movie.api.register(bp_v1)
    return bp_v1