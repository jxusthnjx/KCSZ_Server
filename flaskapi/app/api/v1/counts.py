#! /usr/bin/env python3
# -*- coding: utf-8 -*-
# @Author : 王先海
# @Time : 2025/5/15 10:30

from app.libs.redprint import Redprint
from flask import current_app, request, jsonify
from app.libs.sqlhelper import SQLHelper
from app.libs.token_auth import auth, verify_auth_token
from app.libs.utils import get_client_ip
import time
import base64
import uuid
from authlib.jose import jwt


ip_limiter = {}

api = Redprint('counts')

@api.route('/getallcount',methods=['GET'])
def getallcount():
    """
    获取素材总数量
    ---
    tags:
      - 统计模块
    """
    try:
        # 1. 尝试从Redis缓存中获取数据
        redis_client = current_app.extensions.get('redis')
        if redis_client:
            cache_key = "cache:article:total_count"
            try:
                cached_count = redis_client.get(cache_key)
                if cached_count:
                    current_app.logger.debug(f"缓存命中: {cache_key}")
                    return jsonify({
                        'code': 200,
                        'msg': '获取成功',
                        'data': {'count': int(cached_count)}
                    })
            except Exception as e:
                current_app.logger.error(f"[counts][getallcount] Redis缓存读取失败: {str(e)}")

        # 2. 如果缓存未命中,则查询数据库
        sql = "SELECT COUNT(*) as count FROM article;"
        result = SQLHelper.Fetchonedict(sql)
        
        # 检查查询结果
        if result is None:
            return jsonify({
                'code': 500,
                'msg': '获取数据失败',
                'data': {'count': 0}
            })
            
        # 确保返回的count字段存在且为整数
        count = result.get('count', 0)
        if not isinstance(count, int):
            try:
                count = int(count)
            except (TypeError, ValueError):
                count = 0

        # 3. 将数据库查询结果存入Redis缓存
        if redis_client:
            try:
                # 设置1小时过期
                redis_client.set(cache_key, count, ex=3600)
                current_app.logger.debug(f"设置缓存: {cache_key}")
            except Exception as e:
                current_app.logger.error(f"[counts][getallcount] Redis缓存写入失败: {str(e)}")
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': {'count': count}
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getallcount]获取素材总数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        # 发生异常时返回错误信息
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': {'count': 0}
        })

@api.route('/getnews_today',methods=['GET'])
def getnews_today():
    """
    获取今日新闻数量
    ---
    tags:
      - 统计模块
    """
    try:
        sql = "SELECT COUNT(*) as count FROM article WHERE DATE(createdate) = CURRENT_DATE"
        result = SQLHelper.Fetchonedict(sql)
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': {'count': result['count']}
        })
    except Exception as e:
        current_app.logger.error(f"[counts][getnews_today]获取今日新闻数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': {'count': 0}
        })

@api.route('/getcountbydepartment_reviewer',methods=['GET'])
@auth.login_required
def getcountbydepartment_reviewer():
    """
    获取各部门审核通过的素材数量,系部管理员
    ---
    tags:
      - 统计模块
    security:
      - basicAuth: []
    """
    try:
        # 1. 尝试从Redis缓存中获取数据
        redis_client = current_app.extensions.get('redis')
        if redis_client:
            cache_key = "cache:department_reviewer_counts"
            try:
                cached_data = redis_client.get(cache_key)
                if cached_data:
                    current_app.logger.debug(f"缓存命中: {cache_key}")
                    return jsonify(json.loads(cached_data))
            except Exception as e:
                current_app.logger.error(f"[counts][getcountbydepartment_reviewer] Redis缓存读取失败: {str(e)}")

        # 2. 如果缓存未命中，则查询数据库
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT department, COUNT(*) as count 
            FROM article 
            WHERE departmentreview = true 
            GROUP BY department
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果
        if result is None:
            result = []
            
        # 确保每个记录的count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
            # 确保department字段不为空
            if not item.get('department'):
                item['department'] = '未知部门'
                
        response_data = {
            'code': 200,
            'msg': '获取成功',
            'data': result
        }

        # 3. 将数据库查询结果存入Redis缓存
        if redis_client:
            try:
                # 使用json.dumps序列化，并设置10分钟过期
                redis_client.set(cache_key, json.dumps(response_data), ex=600)
                current_app.logger.debug(f"设置缓存: {cache_key}")
            except Exception as e:
                current_app.logger.error(f"[counts][getcountbydepartment_reviewer] Redis缓存写入失败: {str(e)}")

        return jsonify(response_data)
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbydepartment_reviewer]获取各部门审核通过的素材数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

@api.route('/getcountbydepartment_notreviewer',methods=['GET'])
@auth.login_required
def getcountbydepartment_notreviewer():
    """
    获取各部门未审核的素材数量,系部管理员
    ---
    tags:
      - 统计模块
    security:
      - basicAuth: []
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT department, COUNT(*) as count 
            FROM article 
            WHERE departmentreview = false 
            GROUP BY department
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果
        if result is None:
            result = []
            
        # 确保每个记录的count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
            # 确保department字段不为空
            if not item.get('department'):
                item['department'] = '未知部门'
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbydepartment_notreviewer]获取各部门未审核的素材数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

@api.route('/getcountbyideological_reviewer',methods=['GET'])
@auth.login_required
def getcountbyideological_reviewer():
    """
    获取思政办审核通过的素材数量,思政办
    ---
    tags:
      - 统计模块
    security:
      - basicAuth: []
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = "SELECT COUNT(*) as count FROM article WHERE ideologicalreview = true"
        result = SQLHelper.Fetchonedict(sql)
        
        # 处理查询结果
        if result is None:
            result = {'count': 0}
            
        # 确保count字段为整数
        try:
            result['count'] = int(result['count'])
        except (TypeError, ValueError):
            result['count'] = 0
            
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbyideological_reviewer]获取思政办审核通过的素材数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': {'count': 0}
        })

@api.route('/getcountbyideological_notreviewer',methods=['GET'])
@auth.login_required
def getcountbyideological_notreviewer():
    """
    获取思政办未审核的素材数量,思政办
    ---
    tags:
      - 统计模块
    security:
      - basicAuth: []
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = "SELECT COUNT(*) as count FROM article WHERE departmentreview = true and ideologicalreview = false"
        result = SQLHelper.Fetchonedict(sql)
        
        # 处理查询结果
        if result is None:
            result = {'count': 0}
            
        # 确保count字段为整数
        try:
            result['count'] = int(result['count'])
        except (TypeError, ValueError):
            result['count'] = 0
            
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbyideological_notreviewer]获取思政办未审核的素材数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': {'count': 0}
        })

@api.route('/getcountbyparty_reviewer',methods=['GET'])
@auth.login_required
def getcountbyparty_reviewer():
    """
    获取党办审核通过的素材数量,党办
    ---
    tags:
      - 统计模块
    security:
      - basicAuth: []
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = "SELECT COUNT(*) as count FROM article WHERE partyreview = 1"
        result = SQLHelper.Fetchonedict(sql)
        
        # 处理查询结果
        if result is None:
            result = {'count': 0}
            
        # 确保count字段为整数
        try:
            result['count'] = int(result['count'])
        except (TypeError, ValueError):
            result['count'] = 0
            
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbyparty_reviewer]获取党办审核通过的素材数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': {'count': 0}
        })

@api.route('/getcountbyparty_notreviewer',methods=['GET'])
@auth.login_required
def getcountbyparty_notreviewer():
    """
    获取党办未审核的素材数量,党办
    ---
    tags:
      - 统计模块
    security:
      - basicAuth: []
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = "SELECT COUNT(*) as count FROM article WHERE ideologicalreview = true and partyreview = 0"
        result = SQLHelper.Fetchonedict(sql)
        
        # 处理查询结果
        if result is None:
            result = {'count': 0}
            
        # 确保count字段为整数
        try:
            result['count'] = int(result['count'])
        except (TypeError, ValueError):
            result['count'] = 0
            
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbyparty_notreviewer]获取党办未审核的素材数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': {'count': 0}
        })

@api.route('/getcountbytypeone',methods=['GET'])
def getcountbytypeone():
    """
    获取一级分类新闻数量
    ---
    tags:
      - 统计模块
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT COALESCE(typeone, '未分类') as typeone,
                   COUNT(*) as count 
            FROM article 
            GROUP BY typeone
            ORDER BY count DESC
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果为空的情况
        if result is None:
            result = []
            
        # 确保count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbytypeone]获取一级分类新闻数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

@api.route('/getcountbytypetwo',methods=['GET'])
def getcountbytypetwo():
    """
    获取二级分类新闻数量
    ---
    tags:
      - 统计模块
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT COALESCE(typetwo, '未分类') as typetwo,
                   COUNT(*) as count 
            FROM article 
            GROUP BY typetwo
            ORDER BY count DESC
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果为空的情况
        if result is None:
            result = []
            
        # 确保count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbytypetwo]获取二级分类新闻数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

@api.route('/getcountbytypethree',methods=['GET'])
def getcountbytypethree():
    """
    获取三级分类新闻数量
    ---
    tags:
      - 统计模块
    responses:
      200:
        description: 获取成功
      500:
        description: 服务器内部错误
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT COALESCE(typethree, '未分类') as typethree,
                   COUNT(*) as count 
            FROM article 
            GROUP BY typethree
            ORDER BY count DESC
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果为空的情况
        if result is None:
            result = []
            
        # 确保每个记录的count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
            # 确保typethree字段不为空
            if not item.get('typethree'):
                item['typethree'] = '未分类'
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getcountbytypethree]获取三级分类新闻数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

@api.route('/getvideo_count',methods=['GET'])
def getvideo_count():
    """
    获取视频素材数量
    ---
    tags:
      - 统计模块
    responses:
      200:
        description: 获取成功
      500:
        description: 服务器内部错误
    """
    try:
        # 1. 尝试从Redis缓存中获取数据
        redis_client = current_app.extensions.get('redis')
        if redis_client:
            cache_key = "cache:video:total_count"
            try:
                cached_count = redis_client.get(cache_key)
                if cached_count:
                    current_app.logger.debug(f"缓存命中: {cache_key}")
                    return jsonify({
                        'code': 200,
                        'msg': '获取成功',
                        'data': {'count': int(cached_count)}
                    })
            except Exception as e:
                current_app.logger.error(f"[counts][getvideo_count] Redis缓存读取失败: {str(e)}")

        # 2. 如果缓存未命中，则查询数据库
        sql = "SELECT COUNT(*) as count FROM article WHERE video_url IS NOT NULL AND video_url != '';"
        result = SQLHelper.Fetchonedict(sql)
        
        # 处理查询结果为空的情况
        if result is None:
            result = {'count': 0}
            
        # 确保count字段为整数
        try:
            result['count'] = int(result['count'])
        except (TypeError, ValueError):
            result['count'] = 0

        # 3. 将数据库查询结果存入Redis缓存
        if redis_client:
            try:
                # 设置1小时过期
                redis_client.set(cache_key, result['count'], ex=3600)
                current_app.logger.debug(f"设置缓存: {cache_key}")
            except Exception as e:
                current_app.logger.error(f"[counts][getvideo_count] Redis缓存写入失败: {str(e)}")
            
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][getvideo_count]获取视频素材数量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': {'count': 0}
        })


@api.route('/get_view_count',methods=['GET'])
def get_view_count():
    """
    获取浏览量
    ---
    tags:
      - 统计模块
    responses:
      200:
        description: 获取成功
      500:
        description: 服务器内部错误
    """
    try:
        # 网站总访问量统计所有浏览事件，直接查库保证新记录立即生效
        sql = "SELECT COUNT(*) as count FROM view_record"
        result = SQLHelper.Fetchonedict(sql)
        
        # 处理查询结果为空的情况
        if result is None:
            result = {'count': 0}
            
        # 确保count字段为整数
        try:
            result['count'] = int(result['count'])
        except (TypeError, ValueError):
            result['count'] = 0
            
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
    except Exception as e:
        current_app.logger.error(f"[counts][get_view_count]获取浏览量时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': {'count': 0}
        })

@api.route('/get_typeone_count',methods=['GET'])
def get_typeone_count():
    """
    获取素材一级分类分组统计
    ---
    tags:
      - 统计模块
    responses:
      200:
        description: 获取成功
      500:
        description: 服务器内部错误
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT COALESCE(typeone, '未分类') as typeone,
                   COUNT(*) as count 
            FROM article 
            GROUP BY typeone
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果
        if result is None:
            result = []
            
        # 确保每个记录的count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
            # 确保typeone字段不为空
            if not item.get('typeone'):
                item['typeone'] = '未分类'
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][get_typeone_count]获取素材一级分类分组统计时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

@api.route('/get_typetwo_count',methods=['GET'])
def get_typetwo_count():
    """
    获取素材二级分类分组统计
    ---
    tags:
      - 统计模块
    responses:
      200:
        description: 获取成功
      500:
        description: 服务器内部错误
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT COALESCE(typetwo, '未分类') as typetwo,
                   COUNT(*) as count 
            FROM article 
            GROUP BY typetwo
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果
        if result is None:
            result = []
            
        # 确保每个记录的count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
            # 确保typetwo字段不为空
            if not item.get('typetwo'):
                item['typetwo'] = '未分类'
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][get_typetwo_count]获取素材二级分类分组统计时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

@api.route('/get_department_count',methods=['GET'])
def get_department_count():
    """
    获取部门素材数量分组统计
    ---
    tags:
      - 统计模块
    responses:
      200:
        description: 获取成功
      500:
        description: 服务器内部错误
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT COALESCE(department, '未知部门') as department,
                   COUNT(*) as count 
            FROM article 
            GROUP BY department
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果
        if result is None:
            result = []
            
        # 确保每个记录的count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
            # 确保department字段不为空
            if not item.get('department'):
                item['department'] = '未知部门'
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][get_department_count]获取部门素材数量分组统计时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

@api.route('/get_department_notreview_group',methods=['GET'])
def get_department_notreview_group():
    """
    获取部门未审核素材数量分组统计
    ---
    tags:
      - 统计模块
    responses:
      200:
        description: 获取成功
      500:
        description: 服务器内部错误
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT COALESCE(department, '未知部门') as department,
                   COUNT(*) as count 
            FROM article where departmentreview=false
            GROUP BY department
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果
        if result is None:
            result = []
            
        # 确保每个记录的count字段为整数
        for item in result:
            try:
                item['count'] = int(item['count'])
            except (TypeError, ValueError):
                item['count'] = 0
            # 确保department字段不为空
            if not item.get('department'):
                item['department'] = '未知部门'
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts][get_department_count]获取部门素材数量分组统计时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })

VIEW_EVENT_TYPES = ('home_view', 'article_view', 'movie_play', 'menu_page_view')


def _optional_uuid(value):
    """把可选的 UUID 参数标准化，空值返回 None，非法值抛出 ValueError。"""
    if value is None or value == '':
        return None
    if not isinstance(value, str):
        raise ValueError('invalid uuid')
    return str(uuid.UUID(value.strip()))


def _get_optional_user_id():
    """公开浏览接口不强制登录，已携带有效 token 时尽量关联到 users.id。"""
    authorization = request.headers.get('Authorization') or ''
    if not authorization.lower().startswith('basic '):
        return None
    try:
        encoded = authorization.split(None, 1)[1].strip()
        decoded = base64.b64decode(encoded).decode('utf-8')
        token = decoded.split(':', 1)[0]
        if not token:
            return None
        user = verify_auth_token(token)
        return int(user['uid']) if user and user.get('uid') is not None else None
    except Exception:
        return None


@api.route('/addviewrecord', methods=['POST'])
def addviewrecord():
    """
    记录一次浏览事件（不按用户或时间去重）。
    可记录：首页浏览、文章浏览、电影播放、菜单/其他页面浏览。
    浏览器端的 visitor_id/session_id 仅用于标识访客，服务端仍会校验所有字段。
    """
    try:
        data = request.get_json(silent=True)
        # 兼容未升级前端仍不传参数调用：按首页浏览记录
        if data is None or data == {}:
            data = {'event_type': 'home_view', 'page_path': '/', 'page_title': '首页'}
        if not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})

        event_type = data.get('event_type')
        if event_type not in VIEW_EVENT_TYPES:
            return jsonify({'code': 400, 'msg': '无效的浏览事件类型'})

        try:
            target_id = _optional_uuid(data.get('target_id'))
        except (ValueError, TypeError, AttributeError):
            return jsonify({'code': 400, 'msg': 'target_id必须是有效的UUID格式'})

        if event_type in ('article_view', 'movie_play') and not target_id:
            return jsonify({'code': 400, 'msg': '缺少浏览目标ID'})

        page_path = data.get('page_path')
        if page_path is None or page_path == '':
            if event_type == 'home_view':
                page_path = '/'
            elif event_type == 'article_view':
                page_path = f'/article/{target_id}'
            elif event_type == 'movie_play':
                page_path = f'/movie/{target_id}'
            else:
                return jsonify({'code': 400, 'msg': '缺少页面路径'})
        if not isinstance(page_path, str):
            return jsonify({'code': 400, 'msg': 'page_path参数错误'})
        page_path = page_path.strip()
        if not page_path.startswith('/') or len(page_path) > 500:
            return jsonify({'code': 400, 'msg': 'page_path参数不合法'})

        page_title = data.get('page_title')
        if page_title is not None:
            if not isinstance(page_title, str):
                return jsonify({'code': 400, 'msg': 'page_title参数错误'})
            page_title = page_title.strip()[:255] or None
        elif event_type == 'home_view':
            page_title = '首页'

        client_ip = get_client_ip()
        user_agent = request.headers.get('User-Agent') or None
        user_id = _get_optional_user_id()

        # 访客/会话 ID 缺失或格式异常时不丢弃事件，退化为按 IP+UA 生成的匿名标识
        try:
            visitor_id = _optional_uuid(data.get('visitor_id'))
        except (ValueError, TypeError, AttributeError):
            visitor_id = None
        if not visitor_id:
            fallback_key = f"view-record:{client_ip}:{user_agent or ''}"
            visitor_id = str(uuid.uuid5(uuid.NAMESPACE_URL, fallback_key))

        try:
            session_id = _optional_uuid(data.get('session_id'))
        except (ValueError, TypeError, AttributeError):
            session_id = None

        conn, cursor = SQLHelper.open()
        try:
            if event_type == 'article_view':
                cursor.execute("SELECT title FROM article WHERE id = %s", (target_id,))
                target = cursor.fetchone()
                if not target:
                    conn.rollback()
                    return jsonify({'code': 404, 'msg': '文章不存在'})
                if target.get('title'):
                    page_title = str(target['title'])[:255]
            elif event_type == 'movie_play':
                cursor.execute("SELECT title FROM movie WHERE id = %s", (target_id,))
                target = cursor.fetchone()
                if not target:
                    conn.rollback()
                    return jsonify({'code': 404, 'msg': '电影不存在'})
                if target.get('title'):
                    page_title = str(target['title'])[:255]

            insert_sql = """
                INSERT INTO view_record (
                    event_type, target_id, page_path, page_title,
                    visitor_id, session_id, user_id, ip, user_agent
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_sql, (
                event_type, target_id, page_path, page_title,
                visitor_id, session_id, user_id, client_ip, user_agent
            ))

            view_count = None
            if event_type == 'article_view':
                cursor.execute(
                    "UPDATE article SET view_count = COALESCE(view_count, 0) + 1 "
                    "WHERE id = %s RETURNING view_count",
                    (target_id,)
                )
                updated = cursor.fetchone()
                if updated:
                    view_count = int(updated['view_count'])
            elif event_type == 'movie_play':
                cursor.execute(
                    "UPDATE movie SET view_count = COALESCE(view_count, 0) + 1 "
                    "WHERE id = %s RETURNING view_count",
                    (target_id,)
                )
                updated = cursor.fetchone()
                if updated:
                    view_count = int(updated['view_count'])

            conn.commit()
            response_data = {'code': 200, 'msg': '记录成功'}
            if view_count is not None:
                response_data['data'] = {'view_count': view_count}
            return jsonify(response_data)
        except Exception as e:
            conn.rollback()
            current_app.logger.error(
                f"[counts][addviewrecord]写入浏览记录时发生错误: {str(e)},IP:{get_client_ip()}"
            )
            return jsonify({'code': 500, 'msg': '记录失败'})
        finally:
            SQLHelper.close(conn, cursor)
    except Exception as e:
        current_app.logger.error(
            f"[counts][addviewrecord]增加浏览量时服务器内部错误: {str(e)},IP:{get_client_ip()}"
        )
        return jsonify({'code': 500, 'msg': '记录失败'})

@api.route('/get_typetwo_group_count',methods=['GET'])
def get_typetwo_group_count():
    """
    获取二级分类的分组统计
    ---
    tags:
      - 统计模块
    responses:
      200:
        description: 获取成功
      500:
        description: 服务器内部错误
    """
    try:
        # 使用参数化查询,避免SQL注入
        sql = """
            SELECT 
    typeone,
    typetwo,
    COUNT(*) AS count
FROM article
GROUP BY typeone, typetwo
ORDER BY typeone, count DESC;
        """
        result = SQLHelper.Fetchalldict(sql)
        
        # 处理查询结果
        if result is None:
            result = []
                
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[counts]get_typetwo_group_count]获取二级分类的分组统计时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
            'data': []
        })
