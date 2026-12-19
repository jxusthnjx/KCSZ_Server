#! /usr/bin/env python3
# -*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2025/5/15 10:30


from app.libs.redprint import Redprint
from flask import current_app, request, jsonify
from app.libs.sqlhelper import SQLHelper
from app.libs.utils import get_client_ip
from app.libs.token_auth import auth
from app.libs.error_code import DatabaseError
import json
import uuid
import datetime

api = Redprint('news')

# getnewslistsbyarticlekey 不传 limit 时（返回全部数据）单次返回的硬上限，
# 防止某个关键词意外命中过多素材导致响应体过大、内存被打满。
ALL_ROWS_HARD_LIMIT = 500

@api.route('/getnewsbyid',methods=['POST'])
def getnewsbyid():
    """
    根据id查询article表已审核的记录，素材详情
    ---
    tags:
      - 素材模块
    parameters:
      - name: id
        in: body
        type: string
        required: true
        description: 素材id(UUID格式)
    responses:
      200:
        description: 查询成功
      400:
        description: 参数错误
      404:
        description: 素材不存在
      500:
        description: 服务器内部错误
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})
            
        if 'id' not in data:
            return jsonify({'code': 400, 'msg': '缺少素材ID参数'})
            
        article_id = data['id']
        # 验证UUID格式
        try:
            uuid.UUID(article_id)
        except ValueError:
            return jsonify({'code': 400, 'msg': '素材ID必须是有效的UUID格式'})
            
        # 查询素材
        sql = """
            SELECT * FROM article 
            WHERE id = %s 
            AND departmentreview = true 
            AND ideologicalreview = true 
            AND partyreview = 1
        """
        result = SQLHelper.Fetchonedict(sql, article_id)
        if result is None:
            return jsonify({'code': 404, 'msg': '素材不存在'})

        # 文章浏览量及浏览记录统一由 /counts/addviewrecord 的 article_view 事件处理
        return jsonify({'code': 200, 'msg': '成功', 'data': result})
    except Exception as e:
        current_app.logger.error(f"[news][getnewsbyid]获取素材详情时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})

@api.route('/getnewslistsbytype',methods=['POST'])
def getnewslistsbytype():
    """
    根据类型查询article表已审核的列表，素材列表（分页查询）
    ---
    tags:
      - 素材模块
    parameters:
      - name: newstype
        in: body
        type: string
        required: true
        description: 素材类型
      - name: str
        in: body
        type: string
        required: true
        description: 类型值
      - name: limit
        in: body
        type: int
        required: true
        description: 每页数量
      - name: offset
        in: body
        type: int
        required: true
        description: 偏移量
    responses:
      200:
        description: 查询成功
      400:
        description: 参数错误
      404:
        description: 素材类型不存在
      500:
        description: 服务器内部错误
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})
            
        required_fields = ['newstype', 'str', 'limit', 'offset']
        if not all(field in data for field in required_fields):
            return jsonify({'code': 400, 'msg': '缺少必要的查询参数'})
            
        # 验证参数类型
        try:
            limit = int(data['limit'])
            offset = int(data['offset'])
            if limit <= 0 or offset < 0:
                return jsonify({'code': 400, 'msg': '分页参数无效'})
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'msg': '分页参数必须是整数'})
            
        # 验证素材类型
        valid_types = ['typeone', 'typetwo', 'typethree']
        newstype = data['newstype']
        type_value = data['str']
        if newstype not in valid_types:
            return jsonify({'code': 404, 'msg': '素材类型不存在'})
        
        # 1. 尝试从Redis缓存中获取数据
        redis_client = current_app.extensions.get('redis')
        if redis_client:
            cache_key = f"cache:news_by_type:{newstype}:{type_value}:{limit}:{offset}"
            try:
                cached_data = redis_client.get(cache_key)
                if cached_data:
                    current_app.logger.debug(f"缓存命中: {cache_key}")
                    return jsonify(json.loads(cached_data))
            except Exception as e:
                current_app.logger.error(f"[news][getnewslistsbytype] Redis缓存读取失败: {str(e)}")

        # 2. 如果缓存未命中，则查询数据库
        # 构建SQL查询
        base_conditions = "departmentreview = true and ideologicalreview = true and partyreview = 1"
        
        # 查询总记录数
        count_sql = f"select count(*) as total from article where {newstype} = %s and {base_conditions};"
        total = SQLHelper.Fetchonedict(count_sql, type_value)
        
        # 查询分页数据
        sql = f"""
            select id,title,source,department,createdate,applicablemajors,articlekey,author,typeone,typetwo,typethree,contentkey,view_count
            from article 
            where {newstype} = %s and {base_conditions}
            LIMIT %s OFFSET %s;
        """
        result = SQLHelper.Fetchalldict(sql, type_value, limit, offset)
        
        response_data = {
            'data': result,
            'total': total['total'] if total else 0,
            'code': 200,
            'msg': '成功'
        }

        # 3. 将数据库查询结果存入Redis缓存
        if redis_client:
            try:
                # 使用json.dumps序列化，并设置10分钟过期
                redis_client.set(cache_key, json.dumps(response_data, default=str), ex=600)
                current_app.logger.debug(f"设置缓存: {cache_key}")
            except Exception as e:
                current_app.logger.error(f"[news][getnewslistsbytype] Redis缓存写入失败: {str(e)}")

        return jsonify(response_data)
        
    except Exception as e:
        current_app.logger.error(f"[news][getnewslistsbytype]根据类型查询素材列表时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})

@api.route('/getnewslistsbyviewcount',methods=['GET'])
def getnewslistsbyviewcount():
    """
    根据浏览量查询article表已审核的列表，10条记录,按浏览量降序排序
    ---
    tags:
      - 素材模块
    responses:
      200:
        description: 成功返回文章列表
      500:
        description: 服务器内部错误
    """
    try:
        # 构建SQL查询
        sql = """
            SELECT id, title, createdate, view_count 
            FROM article 
            WHERE departmentreview = true 
                AND ideologicalreview = true 
                AND partyreview = 1 
            ORDER BY view_count DESC 
            LIMIT 10;
        """
        
        # 执行查询
        result = SQLHelper.Fetchalldict(sql)
        
        # 返回结果
        return jsonify({
            'code': 200,
            'msg': '成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[news][getnewslistsbyviewcount]根据浏览量查询素材列表时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '服务器内部错误',
            'data': []
        })

@api.route('/getnewslistsbycreatedate',methods=['GET'])
def getnewslistsbycreatedate():
    """
    根据创建时间查询article表已审核的列表，10条记录,按创建时间降序排序
    ---
    tags:
      - 素材模块
    responses:
      200:
        description: 成功返回文章列表
      500:
        description: 服务器内部错误
    """
    try:
        # 构建SQL查询
        sql = """
            SELECT id, title, createdate, view_count 
            FROM article 
            WHERE departmentreview = true 
                AND ideologicalreview = true 
                AND partyreview = 1 
            ORDER BY createdate DESC 
            LIMIT 10;
        """
        
        # 执行查询
        result = SQLHelper.Fetchalldict(sql)
        
        # 返回结果
        return jsonify({
            'code': 200,
            'msg': '成功',
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"[news][getnewslistsbycreatedate]根据创建时间查询素材列表时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '服务器内部错误',
            'data': []
        })

@api.route('/getnewslistsbyrandom',methods=['POST'])
def getnewslistsbyrandom():
    """
    根据随机查询article表已审核的列表，n条记录
    ---
    tags:
      - 素材模块
    parameters:
      - name: num
        in: body
        type: int
        required: true
        description: 数量
    responses:
      200:
        description: 成功返回文章列表
      400:
        description: 参数错误
      500:
        description: 服务器内部错误
    """
    try:
        # 获取并验证请求数据
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据', 'data': []})
            
        if 'num' not in data:
            return jsonify({'code': 400, 'msg': '缺少数量参数', 'data': []})
            
        num = data['num']
        if not isinstance(num, int) or num <= 0:
            return jsonify({'code': 400, 'msg': '数量参数必须为正整数', 'data': []})
            
        # 构建SQL查询
        sql = """
            SELECT id, title, createdate, view_count 
            FROM article 
            WHERE departmentreview = true 
                AND ideologicalreview = true 
                AND partyreview = 1 
            ORDER BY random() 
            LIMIT %s;
        """
        
        # 执行查询
        result = SQLHelper.Fetchalldict(sql, num)
        
        return jsonify({'code': 200, 'msg': '成功', 'data': result})
        
    except Exception as e:
        current_app.logger.error(f"[news][getnewslistsbyrandom]根据随机查询素材列表时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误', 'data': []})



@api.route('/searchfortitle', methods=['POST'])
def searchfortitle():
    """
    根据标题或关键词模糊搜索文章，支持分页。
    ---
    tags:
      - 素材模块
    parameters:
      - name: keyword
        in: body
        type: string
        required: true
        description: 搜索关键词
      - name: limit
        in: body
        type: int
        required: false
        description: 每页数量，默认10
      - name: offset
        in: body
        type: int
        required: false
        description: 偏移量，默认0
    responses:
      200:
        description: 查询成功
      400:
        description: 参数错误
      500:
        description: 服务器内部错误
    """
    try:
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据', 'data': []})
        
        keyword = data.get('keyword', '').strip()
        if not keyword:
            return jsonify({'code': 400, 'msg': '搜索关键词不能为空', 'data': []})
        
        limit = data.get('limit', 10)
        offset = data.get('offset', 0)
        try:
            limit = int(limit)
            offset = int(offset)
            if limit <= 0 or offset < 0:
                return jsonify({'code': 400, 'msg': '分页参数无效', 'data': []})
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'msg': '分页参数必须为整数', 'data': []})

        # 基础审核条件
        base_conditions = "departmentreview = true and ideologicalreview = true and partyreview = 1"
        
        # 利用pg_trgm索引优化模糊查询
        search_condition = "(title ILIKE %s OR contentkey ILIKE %s)"
        search_param = f"%{keyword}%"

        # 查询总记录数
        count_sql = f"""
            SELECT count(*) AS total 
            FROM article 
            WHERE {base_conditions} AND {search_condition};
        """
        count_result = SQLHelper.Fetchonedict(count_sql, search_param, search_param)
        
        if isinstance(count_result, DatabaseError):
            current_app.logger.error(f"[news][searchfortitle]查询总记录数时数据库错误: {count_result.msg}")
            return jsonify({'code': 500, 'msg': '数据库查询错误', 'data': []})
            
        total = count_result['total'] if count_result else 0

        # 查询分页数据，按创建时间倒序排列
        sql = f"""
            SELECT id, title, articlekey, contentkey, typeone, typetwo, typethree, createdate, view_count, applicablemajors, source
            FROM article 
            WHERE {base_conditions} AND {search_condition}
            ORDER BY createdate DESC
            LIMIT %s OFFSET %s;
        """
        paged_results = SQLHelper.Fetchalldict(sql, search_param, search_param, limit, offset)
        
        if isinstance(paged_results, DatabaseError):
            current_app.logger.error(f"[news][searchfortitle]查询分页数据时数据库错误: {paged_results.msg}")
            return jsonify({'code': 500, 'msg': '数据库查询错误', 'data': []})
        
        return jsonify({'code': 200, 'msg': '成功', 'data': paged_results, 'total': total if total else 0})
    except Exception as e:
        current_app.logger.error(f"[news][searchfortitle]根据标题或关键词搜索文章时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误', 'data': []})

@api.route('/getnewslistsbyarticlekey',methods=['POST'])
def getnewslistsbyarticlekey():
    """
    根据文章articlekey查询article表已审核的列表。
    不传 limit（或 limit<=0）时返回该关键词下的「全部」数据；传 limit>0 时按分页返回。
    ---
    tags:
      - 素材模块
    parameters:
      - name: articlekey
        in: body
        type: string
        required: true
        description: 文章关键词
      - name: limit
        in: body
        type: int
        required: false
        description: 每页数量；不传或<=0 时返回全部数据（最多500条）
      - name: offset
        in: body
        type: int
        required: false
        description: 偏移量，默认0（仅分页模式有效）
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})
            
        if 'articlekey' not in data:
            return jsonify({'code': 400, 'msg': '缺少必要的查询参数'})

        articlekey = data['articlekey']
        if not isinstance(articlekey, str) or not articlekey.strip():
            return jsonify({'code': 400, 'msg': 'articlekey 必须是非空字符串'})

        # limit / offset 改为可选参数：
        #   不传 limit（或 limit <= 0）→ 返回该关键词下「全部」已审核素材（首页视频随机播放用）
        #   传 limit > 0             → 保持原有分页语义（top1 / 特别推荐 / 素材列表页仍在用）
        try:
            raw_limit = data.get('limit', None)
            if raw_limit is None or raw_limit == '' or int(raw_limit) <= 0:
                fetch_all = True
                limit = 0
                offset = 0
            else:
                fetch_all = False
                limit = int(raw_limit)
                offset = int(data.get('offset', 0) or 0)
                if offset < 0:
                    return jsonify({'code': 400, 'msg': '分页参数无效'})
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'msg': '分页参数必须是整数'})

        # 1. 尝试从Redis缓存中获取数据
        redis_client = current_app.extensions.get('redis')
        if redis_client:
            cache_key = f"cache:news_by_articlekey:{articlekey}:{'all' if fetch_all else limit}:{offset}"
            try:
                cached_data = redis_client.get(cache_key)
                if cached_data:
                    current_app.logger.debug(f"缓存命中: {cache_key}")
                    return jsonify(json.loads(cached_data))
            except Exception as e:
                current_app.logger.error(f"[news][getnewslistsbyarticlekey] Redis缓存读取失败: {str(e)}")

        # 2. 如果缓存未命中，则查询数据库
        # 构建SQL查询
        base_conditions = "departmentreview = true and ideologicalreview = true and partyreview = 1 and articlekey @> %s::varchar[]"
        
        # 查询总记录数
        count_sql = f"select count(*) as total from article where {base_conditions};"
        total = SQLHelper.Fetchonedict(count_sql, [articlekey])
        
        # 查询分页数据（fetch_all 时不带 LIMIT/OFFSET，一次返回全部）
        base_sql = f"""
            select id,title,video_url,source,department,createdate,applicablemajors,articlekey,author,typeone,typetwo,typethree,contentkey,view_count
            from article 
            where {base_conditions}
            order by createdate desc
        """
        if fetch_all:
            result = SQLHelper.Fetchalldict(base_sql + " LIMIT %s;", [articlekey], ALL_ROWS_HARD_LIMIT)
        else:
            result = SQLHelper.Fetchalldict(base_sql + " LIMIT %s OFFSET %s;", [articlekey], limit, offset)
        
        response_data = {
            'data': result,
            'total': total['total'] if total else 0,
            'code': 200,
            'msg': '成功'
        }

        # 3. 将数据库查询结果存入Redis缓存
        if redis_client:
            try:
                # 使用json.dumps序列化，并设置10分钟过期
                redis_client.set(cache_key, json.dumps(response_data, default=str), ex=600)
                current_app.logger.debug(f"设置缓存: {cache_key}")
            except Exception as e:
                current_app.logger.error(f"[news][getnewslistsbyarticlekey] Redis缓存写入失败: {str(e)}")

        return jsonify(response_data)
        
    except Exception as e:
        current_app.logger.error(f"[news][getnewslistsbyarticlekey]根据文章articlekey查询素材列表时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})


@api.route('/getnewslistsbyarticlekeys', methods=['POST'])
def getnewslistsbyarticlekeys():
    """首页专题列表批量查询，一次请求返回多个关键词各自的已审核素材。"""
    try:
        data = request.get_json()
        if not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})

        raw_keys = data.get('articlekeys')
        if not isinstance(raw_keys, list) or not raw_keys:
            return jsonify({'code': 400, 'msg': 'articlekeys 必须是非空数组'})
        articlekeys = []
        for item in raw_keys:
            if not isinstance(item, str) or not item.strip():
                return jsonify({'code': 400, 'msg': 'articlekeys 中的每一项都必须是非空字符串'})
            key = item.strip()
            if key not in articlekeys:
                articlekeys.append(key)
        if len(articlekeys) > 20:
            return jsonify({'code': 400, 'msg': 'articlekeys 最多支持20项'})

        try:
            limit = int(data.get('limit', 5))
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'msg': 'limit 必须是整数'})
        if limit < 1:
            return jsonify({'code': 400, 'msg': 'limit 必须大于0'})
        limit = min(limit, 50)

        base_conditions = "departmentreview = true and ideologicalreview = true and partyreview = 1 and articlekey @> %s::varchar[]"
        base_sql = f"""
            select id,title,video_url,source,department,createdate,applicablemajors,articlekey,author,typeone,typetwo,typethree,contentkey,view_count
            from article
            where {base_conditions}
            order by createdate desc
        """
        result = {}
        for articlekey in articlekeys:
            rows = SQLHelper.Fetchalldict(base_sql + " LIMIT %s;", [articlekey], limit)
            result[articlekey] = rows or []
        return jsonify({'code': 200, 'msg': '成功', 'data': result})
    except Exception as e:
        current_app.logger.error(f"[news][getnewslistsbyarticlekeys]批量查询专题素材时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})


@api.route('/getallreviewnews',methods=['POST'])
@auth.login_required
def getallreviewnews():
    """
    获取所有已审核的素材，分页查询；支持按标题关键词搜索
    ---
    tags:
      - 素材模块
    parameters:
      - name: limit
        in: body
        type: int
        required: false
        description: 每页数量，默认10
      - name: offset
        in: body
        type: int
        required: false
      - name: keyword
        in: body
        type: string
        required: false
        description: 标题关键词
    responses:
      200:
        description: 查询成功
      400:
        description: 参数错误
      401:
        description: 未授权访问
      500:
        description: 服务器内部错误
    """
    try:
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据', 'data': []})
        limit = data.get('limit', 10)
        offset = data.get('offset', 0)
        try:
            limit = int(limit)
            offset = int(offset)
            if limit <= 0 or offset < 0:
                return jsonify({'code': 400, 'msg': '分页参数无效', 'data': []})
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'msg': '分页参数必须为整数', 'data': []})

        keyword = data.get('keyword', '') or ''
        if not isinstance(keyword, str):
            return jsonify({'code': 400, 'msg': '关键词参数错误', 'data': []})
        keyword = keyword.strip()

        # 构建查询条件
        base_conditions = "departmentreview = true and ideologicalreview = true and partyreview = 1"
        conditions = [base_conditions]
        params = []
        if keyword:
            conditions.append("title ILIKE %s")
            params.append(f"%{keyword}%")
        where_clause = " AND ".join(conditions)

        # 查询总记录数
        count_sql = f"select count(*) as total from article where {where_clause};"
        total = SQLHelper.Fetchonedict(count_sql, *params)

        # 查询分页数据（按创建时间倒序，保证分页稳定）
        sql = f"""
            select id,title,typeone,typetwo,typethree,source,department,createdate,applicablemajors,articlekey,author
            from article
            where {where_clause}
            order by createdate desc, id desc
            LIMIT %s OFFSET %s;
        """
        result = SQLHelper.Fetchalldict(sql, *(params + [limit, offset]))
        if not isinstance(result, list):
            result = []
        for record in result:
            if isinstance(record.get('createdate'), datetime.datetime):
                record['createdate'] = record['createdate'].strftime('%Y-%m-%d %H:%M:%S')

        stats_result = SQLHelper.Fetchonedict("""
            SELECT
                COUNT(*) AS total,
                COUNT(DISTINCT department) AS departments,
                COUNT(DISTINCT typeone) AS typeones
            FROM article
            WHERE departmentreview = true AND ideologicalreview = true AND partyreview = 1
        """)
        stats = {
            'total': int(stats_result.get('total', 0)) if stats_result else 0,
            'departments': int(stats_result.get('departments', 0)) if stats_result else 0,
            'typeones': int(stats_result.get('typeones', 0)) if stats_result else 0,
        }

        response_data = {
            'data': result,
            'total': total['total'] if total else 0,
            'stats': stats,
            'code': 200,
            'msg': '成功'
        }

        return jsonify(response_data)
    except Exception as e:
        current_app.logger.error(f"[news][getallreviewnews]获取所有已审核的素材时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误', 'data': []})

@api.route('/updatearticle',methods=['POST'])
def updatearticle():
    try:
        # 查询所有记录
        sql = "SELECT id FROM article"
        results = SQLHelper.Fetchalldict(sql)
        
        if not results:
            return jsonify({'code': 200, 'msg': '没有需要更新的记录'})
            
        # 遍历并更新每条记录的articleuuid
        for record in results:
            article_uuid = str(uuid.uuid4())
            update_sql = "UPDATE article SET article_uuid = %s WHERE id = %s"
            SQLHelper.Execute(update_sql, article_uuid, record['id'])
            
        return jsonify({'code': 200, 'msg': f'成功更新{len(results)}条记录'})
            
    except Exception as e:
        current_app.logger.error(f"[news][updatearticle]更新素材uuid时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})
