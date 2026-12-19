#!/usr/bin/env python3
# -*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2026/4/25 10:11

from app.libs.redprint import Redprint
from flask import current_app, request, jsonify, g
from app.libs.sqlhelper import SQLHelper
from app.libs.utils import get_client_ip
from app.libs.token_auth import auth
from app.libs.permissions import roles_required
from app.libs.ratelimit import check_rate_limit
from app.libs.upload_security import is_valid_image, is_valid_video
from app.libs.error_code import DatabaseError
import json
import uuid
import os
import time
import datetime
api = Redprint('movie')

@api.route('/getmoviebyid',methods=['POST'])
def getmoviebyid():
    """
    根据id查询movie表的电影详情
    ---
    tags:
      - 电影模块
    parameters:
      - name: id
        in: body
        type: string
        required: true
        description: 电影id(UUID格式)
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
            return jsonify({'code': 400, 'msg': '缺少电影ID参数'})
            
        movie_id = data['id']
        # 验证UUID格式
        try:
            uuid.UUID(movie_id)
        except ValueError:
            return jsonify({'code': 400, 'msg': '电影ID必须是有效的UUID格式'})
            
        # 查询素材
        sql = """
            SELECT * FROM movie 
            WHERE id = %s and review=true
        """
        result = SQLHelper.Fetchonedict(sql, movie_id)
        if result is None:
            return jsonify({'code': 404, 'msg': '电影不存在'})

        # 播放量及播放记录统一由 /counts/addviewrecord 的 movie_play 事件处理
        return jsonify({'code': 200, 'msg': '成功', 'data': result})
    except Exception as e:
        current_app.logger.error(f"[movie][getmoviebyid]获取电影详情时发生错误: {str(e)}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})

@api.route('/getmovielistsbycreatedate', methods=['POST'])
def getmovielistsbycreatedate():
    """
    根据创建时间查询movie表已审核的列表，电影列表（分页查询）
    ---
    tags:
      - 电影模块
    parameters:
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
      500:
        description: 服务器内部错误
    """
    try:
        # 参数校验
        data = request.get_json() or {}
        
        # 获取并验证分页参数，提供默认值
        try:
            limit = int(data.get('limit', 20))
            offset = int(data.get('offset', 0))
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'msg': '分页参数必须是整数'})
            
        if limit <= 0 or limit > 100:
            return jsonify({'code': 400, 'msg': '每页数量必须在1-100之间'})
        if offset < 0:
            return jsonify({'code': 400, 'msg': '偏移量不能为负数'})
        
        # 查询总记录数
        count_sql = "SELECT count(*) as total FROM movie WHERE review = true"
        total_result = SQLHelper.Fetchonedict(count_sql)
        
        # 检查总记录数查询结果
        if isinstance(total_result, DatabaseError):
            current_app.logger.error(f"[movie][getmovielistsbycreatedate]查询总记录数时数据库错误: {total_result.msg}")
            return jsonify({'code': 500, 'msg': '数据库查询错误', 'data': [], 'total': 0})
        
        total = total_result['total'] if total_result else 0
        
        # 构建SQL查询
        sql = """
            SELECT id, title, filename, description, director, year, duration, poster_path, view_count, starring, createdate
            FROM movie
            WHERE review = true
            ORDER BY createdate DESC 
            LIMIT %s OFFSET %s
        """
        
        # 执行查询
        result = SQLHelper.Fetchalldict(sql, limit, offset)
        
        # 检查数据库查询结果
        if isinstance(result, DatabaseError):
            current_app.logger.error(f"[movie][getmovielistsbycreatedate]数据库查询错误: {result.msg}")
            return jsonify({'code': 500, 'msg': '数据库查询错误', 'data': [], 'total': total})
        
        # 返回结果
        return jsonify({
            'code': 200,
            'msg': '成功',
            'data': result or [],
            'total': total
        })
        
    except Exception as e:
        current_app.logger.error(f"[movie][getmovielistsbycreatedate]根据创建时间查询电影列表时发生错误: {str(e)}")
        return jsonify({
            'code': 500,
            'msg': '服务器内部错误',
            'data': [],
            'total': 0
        })

@api.route('/searchformovietitle', methods=['POST'])
def searchformovietitle():
    """
    根据标题模糊搜索电影，支持分页。
    ---
    tags:
      - 电影模块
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
        description: 每页数量，默认24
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
        
        limit = data.get('limit', 20)
        offset = data.get('offset', 0)
        try:
            limit = int(limit)
            offset = int(offset)
            if limit <= 0 or offset < 0:
                return jsonify({'code': 400, 'msg': '分页参数无效', 'data': []})
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'msg': '分页参数必须为整数', 'data': []})

        # 模糊匹配查询条件 - 在标题和关键词中搜索
        search_condition = "title ILIKE %s"
        search_param = f"%{keyword}%"

        # 查询总记录数
        count_sql = f"""
            SELECT count(*) AS total 
            FROM movie 
            WHERE {search_condition} and review=true;
        """
        count_result = SQLHelper.Fetchonedict(count_sql, search_param)
        
        # 检查是否为DatabaseError对象
        if isinstance(count_result, DatabaseError):
            current_app.logger.error(f"[movie][searchformovietitle]查询总记录数时数据库错误: {count_result.msg}")
            return jsonify({'code': 500, 'msg': '数据库查询错误', 'data': []})
            
        total = count_result['total'] if count_result else 0

        # 查询分页数据，按创建时间倒序排列
        sql = f"""
            SELECT id, title, filename,description,director,year,duration,poster_path,view_count,starring,createdate
            FROM movie 
            WHERE {search_condition} and review=true
            ORDER BY createdate DESC
            LIMIT %s OFFSET %s;
        """
        paged_results = SQLHelper.Fetchalldict(sql, search_param, limit, offset)
        
        # 检查是否为DatabaseError对象
        if isinstance(paged_results, DatabaseError):
            current_app.logger.error(f"[movie][searchformovietitle]查询分页数据时数据库错误: {paged_results.msg}")
            return jsonify({'code': 500, 'msg': '数据库查询错误', 'data': []})
        
        return jsonify({'code': 200, 'msg': '成功', 'data': paged_results, 'total': total if total else 0})
    except Exception as e:
        current_app.logger.error(f"[movie][searchformovietitle]根据关键词搜索电影时发生错误: {str(e)}")
        return jsonify({'code': 500, 'msg': '服务器内部错误', 'data': []})


@api.route('/addmovie',methods=['POST'])
@auth.login_required
@roles_required('Admin', 'Ideological')
def addmovie():
    """
    添加电影
    ---
    tags:
      - 电影模块
    parameters:
      - name: title
        in: body
        type: string
        required: true
      - name: filename
        in: body
        type: string
        required: true
      - name: description
        in: body
        type: string
        required: false
      - name: director
        in: body
        type: string
        required: true
      - name: year
        in: body
        type: string
        required: false
      - name: duration
        in: body
        type: string
        required: false
      - name: poster_path
        in: body
        type: string
        required: false
      - name: starring
        in: body
        type: string
        required: false
    """
    try:
        # 获取并验证请求数据
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})
        
        # 验证必填字段
        required_fields = ['title', 'filename']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'code': 400, 'msg': f'{field}是必填字段'})
        
        # 验证字段长度和格式
        if len(data['title']) > 100:
            return jsonify({'code': 400, 'msg': '标题长度不能超过100个字符'})
        
        # 准备SQL参数
        params = (
            data['title'],
            data['filename'],
            data.get('description', ''),
            data.get('director', ''),
            data.get('year', ''),
            data.get('duration', ''),
            data.get('poster_path', ''),
            data.get('starring', '')
        )
        
        # 执行SQL插入
        sql = """
            INSERT INTO movie (title, filename, description, director, year,duration, poster_path, starring) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        conn, cursor = SQLHelper.open()
        try:
            cursor.execute(sql, params)
            conn.commit()
            return jsonify({'code': 200, 'msg': '添加成功'})
        except Exception as e:
            current_app.logger.error(f"[movie][addmovie]添加素材执行SQL语句时发生错误: {str(e)}")
            conn.rollback()
            return jsonify({'code': 500, 'msg': '添加失败'})
        finally:
            SQLHelper.close(conn, cursor)
    except Exception as e:
        current_app.logger.error(f"[movie][addmovie]添加素材时服务器内部错误: {str(e)}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})


@api.route('/uploadimage',methods=['POST'])
@auth.login_required
@roles_required('Admin', 'Ideological')
def uploadimage():
    try:
        allowed, _, retry_after = check_rate_limit(
            'movie_upload_image', g.user.get('username'), 60, 600
        )
        if not allowed:
            return jsonify({'code': 429, 'msg': f'上传过于频繁，请 {max(retry_after, 1)} 秒后再试'})

        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({'code': 400, 'msg': '没有上传文件'})
        
        file = request.files['file']
        if not file or file.filename == '':
            return jsonify({'code': 400, 'msg': '没有选择文件'})
        
        # 允许的图片类型和最大文件大小(10MB)
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'} 
        max_size = 10 * 1024 * 1024
        
        # 检查文件名是否合法
        if not file.filename or '.' not in file.filename:
            return jsonify({'code': 400, 'msg': '文件名不合法'})
            
        # 检查文件类型
        extension = file.filename.rsplit('.', 1)[1].lower()
        if extension not in allowed_extensions:
            return jsonify({'code': 400, 'msg': '不支持的文件类型,仅支持png/jpg/jpeg/gif格式'})
            
        # 检查文件大小
        file.seek(0, 2)
        size = file.tell()
        file.seek(0)
        if size > max_size:
            return jsonify({'code': 400, 'msg': '文件大小不能超过10MB'})
        if not is_valid_image(file):
            return jsonify({'code': 400, 'msg': '文件内容不是有效的图片，请上传真实的 png/jpg/jpeg/gif 文件'})
        
        # 保存路径
        upload_folder = os.path.abspath('static/uploads/movies/images')
        try:
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder, mode=0o755)
        except OSError as e:
            current_app.logger.error(f"[movie][addmovie]上传图片时创建上传目录失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '创建上传目录失败'})
            
        
        timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        unique_id = str(uuid.uuid4().hex)[:8]
        safe_filename = ''.join(c for c in file.filename.rsplit('.', 1)[0] if c.isalnum() or c in ('_', '-'))
        filename = f"{safe_filename}_{timestamp}_{unique_id}.{extension}"
        
        # 检查文件路径是否合法（使用真实路径的公共父目录做强边界判断）
        upload_root = os.path.realpath(upload_folder)
        file_path = os.path.realpath(os.path.join(upload_root, filename))
        if os.path.commonpath([upload_root, file_path]) != upload_root:
            return jsonify({'code': 400, 'msg': '非法的文件路径'})
            
        try:
            # 保存文件
            file.save(file_path)
            # 验证文件是否成功保存
            if not os.path.exists(file_path):
                return jsonify({'code': 500, 'msg': '文件保存失败'})
        except Exception as e:
            current_app.logger.error(f"[movie][addmovie]上传图片时文件保存失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '文件保存失败'})
            
        # 生成URL
        image_url = f"/static/uploads/movies/images/{filename}"
        # 添加操作记录
        conn, cursor = SQLHelper.open()
        sql2 = "insert into operation_record (operation_type,operation_content,operation_user,operation_ip) values (%s,%s,%s,%s);"
        params2 = ('上传图片', image_url, g.user.get('username') or '未知用户', get_client_ip())
        try:
            cursor.execute(sql2, params2)
            conn.commit()
        except Exception as e:
            current_app.logger.error(f"[movie][addmovie]上传图片执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}")
            conn.rollback()
        finally:
            SQLHelper.close(conn, cursor)
        return jsonify({
            'code': 200,
            'msg': '上传成功',
            'location': image_url
        })
    
    except Exception as e:
        current_app.logger.error(f"[manage][uploadimage]上传图片时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})


@api.route('/uploadmovie',methods=['POST'])
@auth.login_required
@roles_required('Admin', 'Ideological')
def uploadmovie():
    try:
        allowed, _, retry_after = check_rate_limit(
            'movie_upload_video', g.user.get('username'), 20, 3600
        )
        if not allowed:
            return jsonify({'code': 429, 'msg': f'上传过于频繁，请 {max(retry_after, 1)} 秒后再试'})

        if 'file' not in request.files:
            return jsonify({'code': 400, 'msg': '没有选择文件'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'code': 400, 'msg': '没有选择文件'})
        # 允许的视频类型
        allowed_extensions = {'mp4', 'webm', 'ogv', 'ogg','mkv'}
        
        # 检查文件类型
        extension = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        if extension not in allowed_extensions:
            return jsonify({'code': 400, 'msg': '请上传mp4格式的视频'})
            
        # 检查文件大小(限制为20GB)
        file.seek(0, 2)
        size = file.tell()
        file.seek(0)
        if size > 20 * 1024 * 1024*1024:
            return jsonify({'code': 400, 'msg': '文件大小不能超过20GB'})
        if not is_valid_video(file, extension):
            return jsonify({'code': 400, 'msg': '文件内容与扩展名不匹配或不是有效的视频文件'})
        
        # 保存路径
        upload_folder = os.path.abspath(os.path.join('static', 'uploads', 'movies'))
        
        try:
            # 创建目录,设置权限
            os.makedirs(upload_folder, mode=0o755, exist_ok=True)
        except OSError as e:
            current_app.logger.error(f"[manage][uploadvideo]上传视频时创建上传目录失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '创建上传目录失败'})
        
        # 使用随机文件名，绝不使用用户原始文件名拼路径
        timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        unique_id = uuid.uuid4().hex[:12]
        filename = f"{timestamp}_{unique_id}.{extension}"
        upload_root = os.path.realpath(upload_folder)
        file_path = os.path.realpath(os.path.join(upload_root, filename))
        if os.path.commonpath([upload_root, file_path]) != upload_root:
            return jsonify({'code': 400, 'msg': '非法的文件路径'})
            
        try:
            # 分块保存大文件，避免内存溢出
            chunk_size = 8 * 1024 * 1024  # 8MB 块大小
            with open(file_path, 'wb') as f:
                while True:
                    chunk = file.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    
            # 验证文件是否成功保存
            if not os.path.exists(file_path):
                return jsonify({'code': 500, 'msg': '文件保存失败'})
                
            # 设置文件权限
            os.chmod(file_path, 0o644)
            
        except Exception as e:
            current_app.logger.error(f"[movie][addmovie]上传视频时文件保存失败: {str(e)},IP:{get_client_ip()}")
            # 保存失败时删除文件
            if os.path.exists(file_path):
                os.remove(file_path)
            return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})
        
        # 生成URL
        video_url = f"/static/uploads/movies/{filename}"
        # 添加操作记录
        conn, cursor = SQLHelper.open()
        sql2 = "insert into operation_record (operation_type,operation_content,operation_user,operation_ip) values (%s,%s,%s,%s);"
        params2 = ('上传电影', video_url, g.user.get('username') or '未知用户', get_client_ip())
        try:
            cursor.execute(sql2, params2)
            conn.commit()
        except Exception as e:
            current_app.logger.error(f"[movie][addmovie]上传电影执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}")
            conn.rollback()
        finally:
            SQLHelper.close(conn, cursor)
        return jsonify({
            'code': 200, 
            'msg': '上传成功', 
            'url': video_url
        })
    except Exception as e:
        current_app.logger.error(f"[movie][addmovie]上传电影服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})


@api.route('/getunreviewmoviesbyIdeological',methods=['POST'])
@auth.login_required
def getunreviewmoviesbyIdeological():
    """
    查询未审核的电影素材（分页查询）
    ---
    tags:
      - 管理模块
    security:
      - basicAuth: []
    parameters:
      - name: parameters
        in: body
        type: object
        required: true
        description: 分页参数
        schema:
          properties:
            limit:
              type: integer
              description: 每页数量，默认10
            offset:
              type: integer
              description: 偏移量，默认0
    responses:
      200:
        description: 返回未审核的素材列表和总记录数
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'msg': '请求参数不能为空'})

        # 获取并验证分页参数
        try:
            limit = int(data.get('limit', 10))
            offset = int(data.get('offset', 0))
            if limit < 1 or offset < 0:
                return jsonify({'code': 400, 'msg': '分页参数不合法'})
        except (TypeError, ValueError):
            return jsonify({'code': 400, 'msg': '分页参数必须为整数'})

        # 验证用户角色
        if not g.user or 'role' not in g.user:
            return jsonify({'code': 401, 'msg': '无效的用户角色'})

        if g.user['role'] != 'Ideological':
            return jsonify({'code': 403, 'msg': '无权限访问'})

        count_sql = "SELECT COUNT(*) as total FROM movie WHERE review = false"
        sql = "SELECT * FROM movie WHERE review = false LIMIT %s OFFSET %s"
        params = (limit, offset)

        # 执行查询
        count_result = SQLHelper.Fetchonedict(count_sql)
        if count_result is None:
            return jsonify({'code': 500, 'msg': '获取总记录数失败'})

        result = SQLHelper.Fetchalldict(sql, *params)
        if result is None:
            result = []

        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result,
            'total': count_result.get('total', 0)
        })

    except Exception as e:
        current_app.logger.error(f"[movie][getunreviewmoviesbyIdeological]获取未审核素材时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试'
        })



@api.route('/reviewmovie',methods=['POST'])
@auth.login_required
def reviewmovie():
    """
    根据id审核电影
    ---
    tags:
      - 管理模块
    security:
      - basicAuth: []
    parameters:
      - name: id
        in: body
        type: string
        required: true
      - name: flag
        in: body
        type: boolean
        required: true
    """
    try:
        # 权限校验：只有思政部（Ideological）角色才能审核电影
        if not g.get('user') or 'role' not in g.user:
            return jsonify({'code': 401, 'msg': '无效的用户角色'})
        if g.user['role'] != 'Ideological':
            return jsonify({'code': 403, 'msg': '无审核权限'})

        # 参数校验
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})

        movie_id = data.get('id')
        flag = data.get('flag')

        try:
            uuid.UUID(movie_id)
        except (ValueError, TypeError, AttributeError):
            return jsonify({'code': 400, 'msg': 'id必须是有效的UUID格式'})

        if not isinstance(flag, bool):
            return jsonify({'code': 400, 'msg': 'flag参数必须为布尔值'})

        # 查询电影是否存在，并取得需要清理的文件路径
        check_sql = "SELECT id, title, filename, poster_path FROM movie WHERE id = %s"
        movie = SQLHelper.Fetchonedict(check_sql, movie_id)
        if isinstance(movie, DatabaseError):
            current_app.logger.error(f"[movie][reviewmovie]查询电影信息时数据库错误: {movie.msg}")
            return jsonify({'code': 500, 'msg': '数据库查询错误'})
        if not movie:
            return jsonify({'code': 404, 'msg': '电影不存在'})

        # 审核通过：将 review 字段设置为 true
        if flag:
            conn, cursor = SQLHelper.open()
            try:
                cursor.execute("UPDATE movie SET review = true WHERE id = %s", (movie_id,))
                if cursor.rowcount == 0:
                    conn.rollback()
                    return jsonify({'code': 404, 'msg': '电影不存在'})
                conn.commit()
                return jsonify({'code': 200, 'msg': '审核成功'})
            except Exception as e:
                conn.rollback()
                current_app.logger.error(
                    f"[movie][reviewmovie]审核电影执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}"
                )
                return jsonify({'code': 500, 'msg': '审核失败'})
            finally:
                SQLHelper.close(conn, cursor)

        # 审核不通过：删除电影记录及对应的视频、图片文件
        static_root = os.path.realpath(
            current_app.static_folder or os.path.join(current_app.root_path, 'static')
        )

        def _resolve_static_file_path(file_path):
            """将数据库中的文件路径解析为 static 目录下的真实路径，防止越界删除。"""
            if not file_path or not isinstance(file_path, str):
                return None
            normalized_path = file_path.replace('\\', '/')
            if normalized_path.startswith('/static/'):
                relative_path = normalized_path[len('/static/'):]
            elif normalized_path.startswith('static/'):
                relative_path = normalized_path[len('static/'):]
            else:
                # 兼容数据库中直接存储绝对文件路径的情况
                candidate = os.path.realpath(file_path)
                try:
                    if candidate != static_root and os.path.commonpath([static_root, candidate]) == static_root:
                        return candidate
                except ValueError:
                    pass
                return None

            target_path = os.path.realpath(os.path.join(static_root, relative_path))
            try:
                if target_path != static_root and os.path.commonpath([static_root, target_path]) == static_root:
                    return target_path
            except ValueError:
                pass
            return None

        conn, cursor = SQLHelper.open()
        try:
            cursor.execute("DELETE FROM movie WHERE id = %s", (movie_id,))
            if cursor.rowcount == 0:
                conn.rollback()
                return jsonify({'code': 404, 'msg': '电影不存在'})

            # 删除视频文件和图片文件
            for field in ('filename', 'poster_path'):
                file_path = _resolve_static_file_path(movie.get(field))
                if file_path and os.path.isfile(file_path):
                    try:
                        os.remove(file_path)
                    except FileNotFoundError:
                        pass

            conn.commit()
            return jsonify({'code': 200, 'msg': '审核成功'})
        except Exception as e:
            conn.rollback()
            current_app.logger.error(
                f"[movie][reviewmovie]删除电影及文件时发生错误: {str(e)},IP:{get_client_ip()}"
            )
            return jsonify({'code': 500, 'msg': '删除失败'})
        finally:
            SQLHelper.close(conn, cursor)

    except Exception as e:
        current_app.logger.error(
            f"[movie][reviewmovie]审核电影时服务器内部错误: {str(e)},IP:{get_client_ip()}"
        )
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})
