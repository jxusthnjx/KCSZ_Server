#! /usr/bin/env python3
# -*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2025/5/15 10:30

import os
import posixpath
import traceback
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

import psycopg2
from app.libs.redprint import Redprint
from flask import current_app, request, jsonify
from app.libs.sqlhelper import SQLHelper
from app.libs.token_auth import auth, get_optional_auth_user
from flask import g
from werkzeug.utils import secure_filename
import datetime
import uuid
import time
from app.libs.utils import get_client_ip
from app.libs.permissions import roles_required, can_access_department, ADMIN_ROLES
from app.libs.ratelimit import check_rate_limit
from app.libs.upload_security import is_valid_image, is_valid_video, reset_stream
from app.libs.html_sanitizer import sanitize_rich_html, sanitize_plain_text

# 全局IP限流字典
ip_limiter = {}
LIMIT_SECONDS = 60  # 1分钟

api = Redprint('manage')


def _submission_is_enabled():
    """读取在线投稿总开关；读取失败时默认关闭。"""
    try:
        result = SQLHelper.Fetchonedict(
            "SELECT submission_enabled FROM site_settings WHERE id = 1"
        )
        return bool(result and result.get('submission_enabled'))
    except Exception:
        return False


def _check_upload_rate(bucket, identity, limit, window_seconds):
    allowed, remaining, retry_after = check_rate_limit(bucket, identity, limit, window_seconds)
    if not allowed:
        return jsonify({
            'code': 429,
            'msg': f'上传过于频繁，请 {max(retry_after, 1)} 秒后再试',
        })
    return None


class _ImageSourceParser(HTMLParser):
    """提取富文本中所有 img 标签的 src 属性。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sources = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != 'img':
            return
        for name, value in attrs:
            if name.lower() == 'src' and value:
                self.sources.append(value)
                break


def _get_content_image_sources(contents):
    if not isinstance(contents, str) or not contents:
        return []
    parser = _ImageSourceParser()
    try:
        parser.feed(contents)
        parser.close()
    except Exception:
        # 单个格式异常的标签不应影响素材记录本身的删除
        current_app.logger.warning("[manage][deletearticlebyid]解析正文图片地址时出现异常")
    return parser.sources


def _resolve_uploaded_media_path(url, allowed_sections):
    """
    将站内上传文件的 URL 安全地解析为本地上传目录中的真实路径。

    只接受无协议、无主机名的 /static/uploads/<section>/... 地址，并限制在
    images 或 videos 目录内，避免正文中的异常地址导致删除任意文件。
    """
    if not isinstance(url, str):
        return None
    raw_url = url.strip()
    if not raw_url:
        return None
    try:
        parsed = urlsplit(raw_url)
    except ValueError:
        return None
    if parsed.scheme or parsed.netloc:
        return None

    decoded_path = unquote(parsed.path or '')
    if not decoded_path or '\x00' in decoded_path or '\\' in decoded_path:
        return None

    normalized = posixpath.normpath('/' + decoded_path.lstrip('/'))
    prefix = '/static/uploads/'
    if not normalized.startswith(prefix):
        return None

    relative_path = normalized[len(prefix):]
    relative_parts = relative_path.split('/')
    if len(relative_parts) < 2 or relative_parts[0] not in allowed_sections:
        return None
    if any(part in ('', '.', '..') for part in relative_parts):
        return None

    upload_root = os.path.realpath(os.path.join('static', 'uploads'))
    allowed_root = os.path.realpath(os.path.join(upload_root, relative_parts[0]))
    candidate_path = os.path.realpath(os.path.join(upload_root, *relative_parts))
    try:
        if os.path.commonpath([allowed_root, candidate_path]) != allowed_root:
            return None
    except ValueError:
        return None
    if candidate_path == allowed_root:
        return None
    return os.path.normcase(candidate_path)


def _get_article_media_paths(video_url, contents):
    """收集素材记录关联的本地视频与正文图片路径，无媒体时返回空集合。"""
    media_paths = set()
    video_path = _resolve_uploaded_media_path(video_url, ('videos',))
    if video_path:
        media_paths.add(video_path)
    for image_url in _get_content_image_sources(contents):
        image_path = _resolve_uploaded_media_path(image_url, ('images',))
        if image_path:
            media_paths.add(image_path)
    return media_paths


def _get_referenced_media_paths(cursor, candidate_paths):
    """查询剩余素材记录仍在引用的上传文件，防止误删共用图片或视频。"""
    if not candidate_paths:
        return set()
    cursor.execute(
        """
        SELECT video_url, contents
        FROM article
        WHERE (video_url IS NOT NULL AND video_url <> '')
           OR LOWER(COALESCE(contents, '')) LIKE '%%<img%%';
        """
    )
    referenced_paths = set()
    for row in cursor.fetchall():
        video_url = row.get('video_url')
        contents = row.get('contents')
        for path in _get_article_media_paths(video_url, contents):
            if path in candidate_paths:
                referenced_paths.add(path)
    return referenced_paths


def _delete_article_media(cursor, media_paths):
    """数据库提交成功后清理不再被引用的上传文件，删除失败仅记录日志。"""
    if not media_paths:
        return
    try:
        referenced_paths = _get_referenced_media_paths(cursor, media_paths)
    except Exception as e:
        current_app.logger.error(
            f"[manage][deletearticlebyid]检查素材媒体引用关系失败，已跳过文件清理: {str(e)}"
        )
        return

    for media_path in media_paths - referenced_paths:
        try:
            if os.path.isfile(media_path):
                os.remove(media_path)
        except FileNotFoundError:
            continue
        except OSError as e:
            current_app.logger.warning(
                f"[manage][deletearticlebyid]删除素材媒体文件失败: {media_path}, 错误: {str(e)}"
            )




@api.route('/addnews',methods=['POST'])
def addnews():
    """
    添加素材
    ---
    tags:
      - 管理模块
    parameters:
      - name: title
        in: body
        type: string
        required: true
      - name: articlekey
        in: body
        type: array
        required: true
      - name: applicablemajors
        in: body
        type: string
        required: true
      - name: contentkey
        in: body
        type: string
        required: true
      - name: video_url
        in: body
        type: string
        required: false
      - name: contents
        in: body
        type: string
        required: true
      - name: typeone
        in: body
        type: string
        required: true
      - name: typetwo
        in: body
        type: string
        required: true
      - name: typethree
        in: body
        type: string
        required: true
      - name: author
        in: body
        type: string
        required: false
      - name: source
        in: body
        type: string
        required: false
      - name: department
        in: body
        type: string
        required: true
    """
    try:
        # 在线投稿功能总开关：关闭时后端同样拒绝提交，防止绕过前台菜单
        if not _submission_is_enabled():
            return jsonify({'code': 403, 'msg': '功能暂时关闭，需要联系思政部门！'})

        # 获取并验证请求数据
        data = request.get_json()
        if not data or not isinstance(data, dict):
            return jsonify({'code': 400, 'msg': '无效的请求数据'})
        
        # 验证必填字段
        required_fields = ['title', 'articlekey', 'applicablemajors', 'contentkey', 
                          'contents', 'typeone', 'typetwo', 'typethree', 'department']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'code': 400, 'msg': f'{field}是必填字段'})
        
        # 验证字段长度和格式
        if len(data['title']) > 100:
            return jsonify({'code': 400, 'msg': '标题长度不能超过100个字符'})
            
        # 验证字段类型
        for field in required_fields:
            if field == 'articlekey':
                if not isinstance(data[field], list):
                    return jsonify({'code': 400, 'msg': f'{field}必须是数组类型'})
            else:
                if not isinstance(data[field], str):
                    return jsonify({'code': 400, 'msg': f'{field}必须是字符串类型'})
        
        
        # 服务端对 HTML 正文执行白名单清洗，对标题和简介去除全部标签
        sanitized_title = sanitize_plain_text(data['title']).strip()
        sanitized_contentkey = sanitize_plain_text(data['contentkey']).strip()
        sanitized_contents = sanitize_rich_html(data['contents']).strip()
        if not sanitized_title or not sanitized_contentkey:
            return jsonify({'code': 400, 'msg': '标题和内容简介不能为空或仅包含 HTML 标签'})
        if not sanitized_contents:
            return jsonify({'code': 400, 'msg': '正文内容不能为空或包含不安全内容'})

        # 准备SQL参数
        params = (
            sanitized_title,
            data['articlekey'],
            data['applicablemajors'],
            sanitized_contentkey,
            data.get('video_url', ''),
            sanitized_contents,
            data['typeone'],
            data['typetwo'],
            data['typethree'],
            sanitize_plain_text(data.get('author', '')),
            sanitize_plain_text(data.get('source', '')),
            data['department']
        )
        
        # 执行SQL插入
        sql = """
            INSERT INTO article (
                title, articlekey, applicablemajors, contentkey, video_url,
                contents, typeone, typetwo, typethree, author, source, department
            ) VALUES (%s, %s::varchar[], %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        conn, cursor = SQLHelper.open()
        try:
            cursor.execute(sql, params)
            # 添加操作记录
            sql2 = "insert into operation_record (operation_type,operation_content,operation_user,operation_ip) values (%s,%s,%s,%s);"
            params2 = ('添加素材', sanitized_title, data['author'], get_client_ip())
            cursor.execute(sql2, params2)
            conn.commit()
            return jsonify({'code': 200, 'msg': '添加成功'})
        except Exception as e:
            current_app.logger.error(f"[manage][addnews]添加素材执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}")
            conn.rollback()
            return jsonify({'code': 500, 'msg': '添加失败'})
        finally:
            SQLHelper.close(conn, cursor)
            
    except Exception as e:
        current_app.logger.error(f"[manage][addnews]添加素材时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'})


@api.route('/uploadimage',methods=['POST'])
def uploadimage():
    try:
        # 关闭投稿时仅允许已登录管理员上传；开放投稿时匿名投稿受频率限制
        admin_user = get_optional_auth_user()
        if not admin_user and not _submission_is_enabled():
            return jsonify({'code': 403, 'msg': '在线投稿功能暂时关闭，暂时无法上传图片'})
        # 匿名公开投稿不做 IP 限流：共享 NAT 出口可能误伤正常用户；仅对已登录管理员按账号限流
        if admin_user:
            rate_error = _check_upload_rate(
                'manage_upload_image', f"user:{admin_user['username']}", 120, 600
            )
            if rate_error:
                return rate_error
        operator = admin_user['username'] if admin_user else '匿名用户'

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
        upload_folder = os.path.abspath('static/uploads/images')
        try:
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder, mode=0o755)
        except OSError as e:
            current_app.logger.error(f"[manage][uploadimage]上传图片时创建上传目录失败: {str(e)},IP:{get_client_ip()}")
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
            current_app.logger.error(f"[manage][uploadimage]上传图片时文件保存失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '文件保存失败'})
            
        # 生成URL
        image_url = f"/static/uploads/images/{filename}"
        # 添加操作记录
        conn, cursor = SQLHelper.open()
        sql2 = "insert into operation_record (operation_type,operation_content,operation_user,operation_ip) values (%s,%s,%s,%s);"
        params2 = ('上传图片', image_url, operator, get_client_ip())
        try:
            cursor.execute(sql2, params2)
            conn.commit()
        except Exception as e:
            current_app.logger.error(f"[manage][uploadimage]上传图片执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}")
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


@api.route('/uploadvideo',methods=['POST'])
def uploadvideo():
    try:
        # 关闭投稿时仅允许已登录管理员上传；开放投稿时匿名投稿受频率限制
        admin_user = get_optional_auth_user()
        if not admin_user and not _submission_is_enabled():
            return jsonify({'code': 403, 'msg': '在线投稿功能暂时关闭，暂时无法上传视频'})
        # 匿名公开投稿不做 IP 限流：共享 NAT 出口可能误伤正常用户；仅对已登录管理员按账号限流
        if admin_user:
            rate_error = _check_upload_rate(
                'manage_upload_video', f"user:{admin_user['username']}", 30, 3600
            )
            if rate_error:
                return rate_error
        operator = admin_user['username'] if admin_user else '匿名用户'

        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({'code': 400, 'msg': '没有选择文件'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'code': 400, 'msg': '没有选择文件'})
            
        # 检查必填参数
        typeone = request.form.get('typeone')
        typetwo = request.form.get('typetwo') 
        typethree = request.form.get('typethree')
        
        if not all([typeone, typetwo, typethree]):
            return jsonify({'code': 400, 'msg': '分类参数不完整'})
            
        # 检查参数合法性
        for param in [typeone, typetwo, typethree]:
            if not param.replace('_','').isalnum():
                return jsonify({'code': 400, 'msg': '分类参数包含非法字符'})
        
        # 允许的视频类型
        allowed_extensions = {'mp4', 'webm', 'ogv', 'ogg'}
        
        # 检查文件类型
        extension = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        if extension not in allowed_extensions:
            return jsonify({'code': 400, 'msg': '请上传mp4格式的视频'})
            
        # 检查文件大小(限制为2GB)
        file.seek(0, 2)
        size = file.tell()
        file.seek(0)
        if size > 4 * 1024 * 1024*1024:
            return jsonify({'code': 400, 'msg': '文件大小不能超过4GB'})
        if not is_valid_video(file, extension):
            return jsonify({'code': 400, 'msg': '文件内容与扩展名不匹配或不是有效的视频文件'})
        
        # 保存路径
        upload_folder = os.path.join('static', 'uploads', 'videos', typeone, typetwo, typethree)
        
        try:
            # 创建目录,设置权限
            os.makedirs(upload_folder, mode=0o755, exist_ok=True)
        except OSError as e:
            current_app.logger.error(f"[manage][uploadvideo]上传视频时创建上传目录失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '创建上传目录失败'})
            
        # 生成安全的文件名
        timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        unique_id = str(uuid.uuid4().hex)[:8]
        #safe_filename = ''.join(c for c in file.filename.rsplit('.', 1)[0] if c.isalnum() or c in ('_', '-'))
        filename = f"{timestamp}_{unique_id}.{extension}"
        
        # 检查文件路径是否合法（使用真实路径的公共父目录做强边界判断）
        upload_root = os.path.realpath('static/uploads/videos')
        file_path = os.path.realpath(os.path.join(upload_folder, filename))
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
            current_app.logger.error(f"[manage][uploadvideo]上传视频时文件保存失败: {str(e)},IP:{get_client_ip()}")
            # 保存失败时删除文件
            if os.path.exists(file_path):
                os.remove(file_path)
            return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})
        
        # 生成URL
        video_url = f"/static/uploads/videos/{typeone}/{typetwo}/{typethree}/{filename}"
        # 添加操作记录
        conn, cursor = SQLHelper.open()
        sql2 = "insert into operation_record (operation_type,operation_content,operation_user,operation_ip) values (%s,%s,%s,%s);"
        params2 = ('上传视频', video_url, operator, get_client_ip())
        try:
            cursor.execute(sql2, params2)
            conn.commit()
        except Exception as e:
            current_app.logger.error(f"[manage][uploadvideo]上传视频执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}")
            conn.rollback()
        finally:
            SQLHelper.close(conn, cursor)
        return jsonify({
            'code': 200, 
            'msg': '上传成功', 
            'url': video_url
        })
    
    except Exception as e:
        current_app.logger.error(f"[manage][uploadvideo]上传视频服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})

@api.route('/getunreviewnewsbydepartment',methods=['POST'])
@auth.login_required
def getunreviewnewsbydepartment():
    """
    根据部门查询未审核的素材（分页查询）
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
            keyword:
              type: string
              description: 按标题、编辑者、来源、部门模糊搜索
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

        keyword = data.get('keyword', '') or ''
        if not isinstance(keyword, str):
            return jsonify({'code': 400, 'msg': '关键词参数错误'})
        keyword = keyword.strip()

        # 根据不同角色构建SQL条件
        base_fields = """
            id, title, applicablemajors, typeone, typetwo, typethree,
            author, source, department, createdate
        """

        if g.user['role'] == 'Party':
            base_condition = "departmentreview = true AND ideologicalreview = true AND partyreview = 0"
            role_params = []
        elif g.user['role'] == 'Ideological':
            base_condition = "departmentreview = true AND ideologicalreview = false"
            role_params = []
        elif g.user['role'] == 'Headman' and g.user.get('department'):
            base_condition = "departmentreview = false AND department = %s"
            role_params = [g.user['department']]
        else:
            return jsonify({'code': 403, 'msg': '无权限访问'})

        overall_result = SQLHelper.Fetchonedict(
            f"SELECT COUNT(*) AS total FROM article WHERE {base_condition}", *role_params
        )
        overall_total = int(overall_result.get('total', 0)) if overall_result else 0

        where_clause = base_condition
        filter_params = []
        if keyword:
            like_value = f"%{keyword}%"
            where_clause += (
                " AND (title ILIKE %s OR COALESCE(author, '') ILIKE %s "
                "OR COALESCE(source, '') ILIKE %s OR COALESCE(department, '') ILIKE %s)"
            )
            filter_params = [like_value, like_value, like_value, like_value]

        all_params = role_params + filter_params
        count_result = SQLHelper.Fetchonedict(
            f"SELECT COUNT(*) AS total FROM article WHERE {where_clause}", *all_params
        )
        if count_result is None:
            return jsonify({'code': 500, 'msg': '获取总记录数失败'})

        sql = f"""
            SELECT {base_fields} FROM article
            WHERE {where_clause}
            ORDER BY createdate DESC, id DESC
            LIMIT %s OFFSET %s
        """
        result = SQLHelper.Fetchalldict(sql, *(all_params + [limit, offset]))
        if not isinstance(result, list):
            result = []
        for record in result:
            if isinstance(record.get('createdate'), datetime.datetime):
                record['createdate'] = record['createdate'].strftime('%Y-%m-%d %H:%M:%S')

        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result,
            'total': count_result.get('total', 0),
            'overall_total': overall_total,
        })

    except Exception as e:
        current_app.logger.error(f"[manage][getunreviewnewsbydepartment]获取未审核素材时发生错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试'
        })

@api.route('/reviewarticle',methods=['POST'])
@auth.login_required
def reviewarticle():
    """
    根据id审核素材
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
      - name: reason
        in: body
        type: string
        required: false
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'msg': '请求参数错误'})
            
        article_id = data.get('id')
        flag = data.get('flag')
        
        # 验证UUID格式
        try:
            uuid.UUID(article_id)
        except (ValueError, TypeError, AttributeError):
            return jsonify({'code': 400, 'msg': 'id必须是有效的UUID格式'})
            
        if not isinstance(flag, bool):
            return jsonify({'code': 400, 'msg': 'flag参数必须为布尔值'})
            
        # 检查文章是否存在并获取文章信息
        check_sql = "SELECT id, title, author, department FROM article WHERE id = %s"
        article = SQLHelper.Fetchonedict(check_sql, article_id)
        if not article:
            return jsonify({'code': 404, 'msg': '文章不存在'})
            
        # 根据角色执行不同的审核逻辑
        conn, cursor = SQLHelper.open()
        try:
            if g.user['role'] == 'Party':
                sql = "UPDATE article SET partyreview = %s,rejectreason = %s WHERE id = %s"
                params = (1 if flag else 2, data.get('reason', ''), article_id)
                review_type = '党办'
            elif g.user['role'] == 'Ideological':
                sql = "UPDATE article SET ideologicalreview = %s WHERE id = %s"
                params = (flag, article_id)
                review_type = '思政部'
            elif g.user['role'] == 'Headman':
                # 检查部门权限
                if article['department'] != g.user.get('department'):
                    return jsonify({'code': 403, 'msg': '无权审核其他部门的文章'})
                sql = "UPDATE article SET departmentreview = %s WHERE id = %s"
                params = (flag, article_id)
                review_type = article['department']
            else:
                return jsonify({'code': 403, 'msg': '无审核权限'})

            # 执行审核更新
            cursor.execute(sql, params)
            
            # 如果审核成功，添加审核记录
            if cursor.rowcount > 0:
                # 准备审核记录数据
                review_result = '审核通过' if flag else '审核不通过'
                review_content = data.get('reason', '') if not flag else '审核通过'
                #更新article表的rejectreason字段
                if not flag and g.user['role'] == 'Party':
                    sql2 = "UPDATE article SET rejectreason = %s WHERE id = %s"
                    params2 = (data.get('reason', ''), article_id)
                    cursor.execute(sql2, params2)
                # 获取客户端IP地址
                client_ip = get_client_ip()
                
                # 插入审核记录
                record_sql = """
                    INSERT INTO review_record (
                        article_title, reviewer, review_result, 
                        review_type, review_content, author,
                        operation_ip
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                record_params = (
                    article['title'],
                    g.user['realname'],
                    review_result,
                    review_type,
                    review_content,
                    article['author'],
                    client_ip
                )
                
                cursor.execute(record_sql, record_params)
                conn.commit()
                return jsonify({'code': 200, 'msg': '审核成功'})
            else:
                conn.rollback()
                return jsonify({'code': 500, 'msg': '审核失败'})
                
        except Exception as e:
            conn.rollback()
            current_app.logger.error(f"[manage][reviewarticle]根据id审核素材执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})
        finally:
            SQLHelper.close(conn, cursor)
            
    except Exception as e:
        current_app.logger.error(f"[manage][reviewarticle]根据id审核素材时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})



@api.route('/deletearticlebyid',methods=['POST'])
@auth.login_required
def deletearticlebyid():
    """
    根据id删除素材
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
      - name: opinion
        in: body
        type: string
        required: false
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'msg': '请求参数错误'})
            
        article_id = data.get('id')
        if not article_id or not isinstance(article_id, str):
            return jsonify({'code': 400, 'msg': 'id参数错误'})
            
        # 验证UUID格式
        try:
            uuid.UUID(article_id)
        except ValueError:
            return jsonify({'code': 400, 'msg': 'id必须是有效的UUID格式'})
            
        # 查询文章是否存在，并读取需要一并清理的媒体信息
        info = SQLHelper.Fetchonedict(
            "select title, author, video_url, contents, department from article where id = %s;",
            article_id,
        )
        if not info:
            return jsonify({'code': 404, 'msg': '素材不存在'})
        media_paths = _get_article_media_paths(info.get('video_url'), info.get('contents'))

        # 仅 Admin / Ideological 可删除任意素材；Headman 只能删除本部门素材
        role = g.user.get('role')
        if role not in ('Admin', 'Ideological', 'Headman'):
            return jsonify({'code': 403, 'msg': '无权限删除素材'})
        if role == 'Headman' and info.get('department') != g.user.get('department'):
            return jsonify({'code': 403, 'msg': '无权删除其他部门的素材'})
            
        conn = None
        cursor = None
        try:
            conn, cursor = SQLHelper.open()
            
            # 开启事务
            conn.autocommit = False
            
            # 删除文章
            cursor.execute("delete from article where id = %s;", (article_id,))
            if cursor.rowcount == 0:
                conn.rollback()
                return jsonify({'code': 404, 'msg': '素材不存在'})
                
            # 添加操作记录
            sql2 = "insert into operation_record (operation_type,operation_content,operation_user,operation_ip) values (%s,%s,%s,%s);"
            params2 = ('删除素材', info['title'], g.user['realname'], get_client_ip())
            cursor.execute(sql2, params2)
            conn.commit()

            # 数据库记录已删除后再清理对应的上传视频和正文图片；
            # 已被其他素材引用的文件不删除，清理失败也不回滚已成功的记录删除。
            _delete_article_media(cursor, media_paths)
            
            return jsonify({'code': 200, 'msg': '删除成功'})
            
        except Exception as e:
            current_app.logger.error(f"[manage][deletearticlebyid]根据id删除素材执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}")
            if conn:
                conn.rollback()
            return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})
            
        finally:
            SQLHelper.close(conn, cursor)
            
    except Exception as e:
        current_app.logger.error(f"[manage][deletearticlebyid]根据id删除素材时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})


@api.route('/getnewsbyid_audit',methods=['POST'])
@auth.login_required
def getnewsbyid_audit():
    """
    根据id查询article表未审核的记录，预览素材
    ---
    tags:
      - 管理模块
    parameters:
      - name: id
        in: body
        type: string
        required: true
        description: 素材id(UUID格式)
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'msg': '请求参数不能为空'})
            
        article_id = data.get('id')
        if not article_id:
            return jsonify({'code': 400, 'msg': 'id参数错误'})
            
        # 验证UUID格式
        try:
            uuid.UUID(article_id)
        except ValueError:
            return jsonify({'code': 400, 'msg': 'id必须是有效的UUID格式'})
            
        # 查询文章
        sql = """
            SELECT id, title, articlekey, applicablemajors, contentkey, 
                   video_url, contents, typeone, typetwo, typethree,
                   author, source, department, createdate,
                   departmentreview, ideologicalreview, partyreview
            FROM article WHERE id = %s
        """
        result = SQLHelper.Fetchonedict(sql, article_id)
        
        if result is None:
            return jsonify({'code': 404, 'msg': '素材不存在'})

        if not can_access_department(result.get('department')):
            return jsonify({'code': 403, 'msg': '无权查看其他部门的素材'})
            
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
            
    except Exception as e:
        current_app.logger.error(f"[manage][getnewsbyid_audit]根据id获取素材时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})
    
@api.route('/updatearticlebyid',methods=['POST'])
@auth.login_required
def updatearticlebyid():
    """
    根据id更新article表,用于编辑素材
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
        description: 素材id(UUID格式)
      - name: title
        in: body
        type: string
        required: true
      - name: articlekey
        in: body
        type: array
        required: true
      - name: applicablemajors
        in: body
        type: string
        required: true
      - name: contentkey
        in: body
        type: string
        required: true
      - name: video_url
        in: body
        type: string
        required: false
      - name: contents
        in: body
        type: string
        required: true
      - name: typeone
        in: body
        type: string
        required: true
      - name: typetwo
        in: body
        type: string
        required: true
      - name: typethree
        in: body
        type: string
        required: true
      - name: author
        in: body
        type: string
        required: false
      - name: source
        in: body
        type: string
        required: false
      - name: department
        in: body
        type: string
        required: true
    """
    try:
        # 参数校验
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'msg': '请求参数不能为空'})

        # 验证必填字段
        required_fields = ['id', 'title', 'articlekey', 'applicablemajors', 'contentkey', 
                         'contents', 'typeone', 'typetwo', 'typethree', 'department']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'code': 400, 'msg': f'{field}不能为空'})

        # 验证UUID格式
        try:
            article_id = data['id']
            uuid.UUID(article_id)
        except (ValueError, TypeError, AttributeError):
            return jsonify({'code': 400, 'msg': 'id必须是有效的UUID格式'})

        # 检查文章是否存在并取得所属部门用于数据范围校验
        check_sql = "SELECT id, department FROM article WHERE id = %s"
        existing_article = SQLHelper.Fetchonedict(check_sql, article_id)
        if not existing_article:
            return jsonify({'code': 404, 'msg': '文章不存在'})
        if not can_access_department(existing_article.get('department')):
            return jsonify({'code': 403, 'msg': '无权编辑其他部门的素材'})

        # 验证字段类型
        for field in required_fields:
            if field == 'id':
                if not isinstance(data[field], str):
                    return jsonify({'code': 400, 'msg': f'{field}必须是字符串类型'})
            elif field == 'articlekey':
                if not isinstance(data[field], list):
                    return jsonify({'code': 400, 'msg': f'{field}必须是数组类型'})
            else:
                if not isinstance(data[field], str):
                    return jsonify({'code': 400, 'msg': f'{field}必须是字符串类型'})

        # 服务端再次执行 HTML 清洗，防止调用方绕过 TinyMCE 直接提交危险标签
        sanitized_title = sanitize_plain_text(data['title']).strip()
        sanitized_contentkey = sanitize_plain_text(data['contentkey']).strip()
        sanitized_contents = sanitize_rich_html(data['contents']).strip()
        if not sanitized_title or not sanitized_contentkey:
            return jsonify({'code': 400, 'msg': '标题和内容简介不能为空或仅包含 HTML 标签'})
        if not sanitized_contents:
            return jsonify({'code': 400, 'msg': '正文内容不能为空或包含不安全内容'})

        # 构建更新参数
        update_fields = {
            'title': sanitized_title,
            'articlekey': data['articlekey'],
            'applicablemajors': data['applicablemajors'],
            'contentkey': sanitized_contentkey,
            'video_url': data.get('video_url', ''),
            'contents': sanitized_contents,
            'typeone': data['typeone'],
            'typetwo': data['typetwo'],
            'typethree': data['typethree'],
            'author': sanitize_plain_text(data.get('author', '')),
            'source': sanitize_plain_text(data.get('source', '')),
            'department': data['department'],
        }
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            # 执行更新
            sql = """
                UPDATE article
                SET title = %s,
                    articlekey = %s::varchar[],
                    applicablemajors = %s,
                    contentkey = %s,
                    video_url = %s,
                    contents = %s,
                    typeone = %s,
                    typetwo = %s,
                    typethree = %s,
                    author = %s,
                    source = %s,
                    department = %s
                WHERE id = %s
            """
            params = tuple(update_fields.values()) + (article_id,)
            cursor.execute(sql, params)
            if cursor.rowcount <= 0:
                conn.rollback()
                current_app.logger.error(
                    f"[manage][updatearticlebyid]更新素材未影响任何行,id={article_id},IP:{get_client_ip()}"
                )
                return jsonify({'code': 500, 'msg': '更新失败，请稍后重试'})

            # 添加操作记录
            sql2 = "insert into operation_record (operation_type,operation_content,operation_user,operation_ip) values (%s,%s,%s,%s);"
            params2 = ('更新素材', sanitized_title, g.user['realname'], get_client_ip())
            cursor.execute(sql2, params2)
            conn.commit()
            return jsonify({'code': 200, 'msg': '更新成功'})
        except Exception as e:
            if conn is not None:
                conn.rollback()
            current_app.logger.error(f"[manage][updatearticlebyid]更新素材失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})
        finally:
            if conn is not None:
                SQLHelper.close(conn, cursor)

    except Exception as e:
        current_app.logger.error(f"[manage][updatearticlebyid]更新素材失败: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})

@api.route('/getreviewrecords',methods=['GET'])
@auth.login_required
@roles_required(*ADMIN_ROLES)
def getreviewrecords():
    """
    获取审核记录（支持关键字、审核结果、审核角色筛选及分页）
    ---
    tags:
      - 管理模块
    security:
      - basicAuth: []
    parameters:
      - name: keyword
        in: query
        type: string
        required: false
        description: 按文章标题、审核人、审核意见、素材编辑人模糊搜索
      - name: review_result
        in: query
        type: string
        required: false
        description: 审核结果
      - name: review_type
        in: query
        type: string
        required: false
        description: 审核角色/部门
      - name: limit
        in: query
        type: integer
        required: false
        description: 每页数量；不传则返回全部记录
      - name: offset
        in: query
        type: integer
        required: false
        description: 偏移量，默认0
    """
    try:
        # 验证用户权限
        if not g.user or 'role' not in g.user:
            return jsonify({'code': 401, 'msg': '无效的用户角色'})

        # 筛选条件（全部使用参数化查询）
        conditions = []
        params = []
        keyword = (request.args.get('keyword') or '').strip()
        review_result = (request.args.get('review_result') or '').strip()
        review_type = (request.args.get('review_type') or '').strip()

        if keyword:
            like_value = f"%{keyword}%"
            conditions.append(
                "(article_title ILIKE %s OR COALESCE(reviewer, '') ILIKE %s "
                "OR COALESCE(review_content, '') ILIKE %s OR COALESCE(author, '') ILIKE %s)"
            )
            params.extend([like_value, like_value, like_value, like_value])
        if review_result:
            conditions.append("review_result = %s")
            params.append(review_result)
        if review_type:
            conditions.append("review_type = %s")
            params.append(review_type)

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

        count_sql = f"SELECT COUNT(*) AS total FROM review_record{where_clause}"
        count_result = SQLHelper.Fetchonedict(count_sql, *params)
        total = int(count_result.get('total', 0)) if count_result else 0

        base_sql = """
            SELECT
                id, article_title, reviewer, review_result,
                review_type, review_content, author, review_date
            FROM review_record
        """
        order_clause = " ORDER BY review_date DESC, id DESC"

        limit_raw = request.args.get('limit')
        if limit_raw is not None:
            try:
                limit = int(limit_raw)
                offset = int(request.args.get('offset', 0))
            except (TypeError, ValueError):
                return jsonify({'code': 400, 'msg': '分页参数必须为整数'})
            if limit < 1 or limit > 1000 or offset < 0:
                return jsonify({'code': 400, 'msg': '分页参数不合法'})

            result = SQLHelper.Fetchalldict(
                base_sql + where_clause + order_clause + " LIMIT %s OFFSET %s",
                *(params + [limit, offset])
            )
        else:
            # 兼容旧调用：不传 limit 时返回全部筛选结果
            result = SQLHelper.Fetchalldict(base_sql + where_clause + order_clause, *params)

        if not isinstance(result, list):
            result = []

        # 格式化日期时间
        for record in result:
            if record.get('review_date'):
                record['review_date'] = record['review_date'].strftime('%Y-%m-%d %H:%M:%S')

        # 全局概览数据
        stats_result = SQLHelper.Fetchonedict("""
            SELECT
                COUNT(*) AS total,
                COUNT(*) FILTER (WHERE review_result = '审核通过') AS passed,
                COUNT(*) FILTER (WHERE review_result <> '审核通过') AS other
            FROM review_record
        """)
        stats = {
            'total': int(stats_result.get('total', 0)) if stats_result else 0,
            'passed': int(stats_result.get('passed', 0)) if stats_result else 0,
            'other': int(stats_result.get('other', 0)) if stats_result else 0,
        }

        # 筛选下拉选项
        type_rows = SQLHelper.Fetchalldict("""
            SELECT DISTINCT review_type FROM review_record
            WHERE review_type IS NOT NULL AND review_type <> ''
            ORDER BY review_type
        """)
        result_rows = SQLHelper.Fetchalldict("""
            SELECT DISTINCT review_result FROM review_record
            WHERE review_result IS NOT NULL AND review_result <> ''
            ORDER BY review_result
        """)
        review_types = [row['review_type'] for row in type_rows] if isinstance(type_rows, list) else []
        review_results = [row['review_result'] for row in result_rows] if isinstance(result_rows, list) else []

        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result,
            'total': total,
            'stats': stats,
            'review_types': review_types,
            'review_results': review_results,
        })

    except Exception as e:
        current_app.logger.error(f"[manage][getreviewrecords]获取审核记录时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试'
        })


@api.route('/getoperation_records',methods=['GET'])
@auth.login_required
@roles_required(*ADMIN_ROLES)
def getoperation_records():
    """
    获取操作记录（支持关键字、操作类型筛选及分页）
    ---
    tags:
      - 管理模块
    security:
      - basicAuth: []
    parameters:
      - name: keyword
        in: query
        type: string
        required: false
        description: 按操作内容、操作人、操作IP、操作类型模糊搜索
      - name: operation_type
        in: query
        type: string
        required: false
        description: 操作类型
      - name: limit
        in: query
        type: integer
        required: false
        description: 每页数量；不传则返回全部记录
      - name: offset
        in: query
        type: integer
        required: false
        description: 偏移量，默认0
    """
    try:
        conditions = []
        params = []
        keyword = (request.args.get('keyword') or '').strip()
        operation_type = (request.args.get('operation_type') or '').strip()
        if keyword:
            like_value = f"%{keyword}%"
            conditions.append(
                "(operation_type ILIKE %s OR COALESCE(operation_content, '') ILIKE %s "
                "OR COALESCE(operation_user, '') ILIKE %s OR COALESCE(operation_ip, '') ILIKE %s)"
            )
            params.extend([like_value, like_value, like_value, like_value])
        if operation_type:
            conditions.append("operation_type = %s")
            params.append(operation_type)

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

        count_result = SQLHelper.Fetchonedict(
            f"SELECT COUNT(*) AS total FROM operation_record{where_clause}", *params
        )
        total = int(count_result.get('total', 0)) if count_result else 0

        base_sql = """
            SELECT
                id, operation_type, operation_content,
                operation_user, operation_ip, operation_date
            FROM operation_record
        """
        order_clause = " ORDER BY operation_date DESC, id DESC"
        limit_raw = request.args.get('limit')
        if limit_raw is not None:
            try:
                limit = int(limit_raw)
                offset = int(request.args.get('offset', 0))
            except (TypeError, ValueError):
                return jsonify({'code': 400, 'msg': '分页参数必须为整数'})
            if limit < 1 or limit > 1000 or offset < 0:
                return jsonify({'code': 400, 'msg': '分页参数不合法'})
            result = SQLHelper.Fetchalldict(
                base_sql + where_clause + order_clause + " LIMIT %s OFFSET %s",
                *(params + [limit, offset])
            )
        else:
            result = SQLHelper.Fetchalldict(base_sql + where_clause + order_clause, *params)

        if not isinstance(result, list):
            result = []

        for record in result:
            if isinstance(record.get('operation_date'), datetime.datetime):
                record['operation_date'] = record['operation_date'].strftime('%Y-%m-%d %H:%M:%S')

        stats_result = SQLHelper.Fetchonedict("""
            SELECT
                COUNT(*) AS total,
                COUNT(DISTINCT operation_type) AS types,
                COUNT(DISTINCT operation_user) AS users,
                COUNT(*) FILTER (WHERE operation_date::date = CURRENT_DATE) AS today
            FROM operation_record
        """)
        stats = {
            'total': int(stats_result.get('total', 0)) if stats_result else 0,
            'types': int(stats_result.get('types', 0)) if stats_result else 0,
            'users': int(stats_result.get('users', 0)) if stats_result else 0,
            'today': int(stats_result.get('today', 0)) if stats_result else 0,
        }

        type_rows = SQLHelper.Fetchalldict("""
            SELECT DISTINCT operation_type FROM operation_record
            WHERE operation_type IS NOT NULL AND operation_type <> ''
            ORDER BY operation_type
        """)
        operation_types = (
            [row['operation_type'] for row in type_rows]
            if isinstance(type_rows, list)
            else []
        )

        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result,
            'total': total,
            'stats': stats,
            'operation_types': operation_types,
        })

    except Exception as e:
        current_app.logger.error(f"[manage][getoperation_records]获取操作记录时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试'
        })

@api.route('/getpartyrejectnews',methods=['GET'])
@auth.login_required
def getpartyrejectnews():
    """
    获取所有党委审核不通过的素材（支持关键字、部门筛选及分页）
    ---
    tags:
      - 管理模块
    security:
      - basicAuth: []
    parameters:
      - name: keyword
        in: query
        type: string
        required: false
        description: 按标题、编辑者、部门、驳回原因模糊搜索
      - name: department
        in: query
        type: string
        required: false
        description: 二级学院/部门
      - name: limit
        in: query
        type: integer
        required: false
        description: 每页数量；不传则返回全部记录
      - name: offset
        in: query
        type: integer
        required: false
        description: 偏移量，默认0
    """
    try:
        if not g.get('user') or g.user.get('role') != 'Ideological':
            return jsonify({'code': 403, 'msg': '无权限访问'})

        conditions = ["partyreview = 2"]
        params = []
        keyword = (request.args.get('keyword') or '').strip()
        department = (request.args.get('department') or '').strip()
        if keyword:
            like_value = f"%{keyword}%"
            conditions.append(
                "(title ILIKE %s OR COALESCE(author, '') ILIKE %s "
                "OR COALESCE(department, '') ILIKE %s OR COALESCE(rejectreason, '') ILIKE %s)"
            )
            params.extend([like_value, like_value, like_value, like_value])
        if department:
            conditions.append("department = %s")
            params.append(department)

        where_clause = " WHERE " + " AND ".join(conditions)

        count_result = SQLHelper.Fetchonedict(
            f"SELECT COUNT(*) AS total FROM article{where_clause}", *params
        )
        total = int(count_result.get('total', 0)) if count_result else 0

        base_sql = """
            SELECT id, title, author, source, department, rejectreason, createdate,
                   typeone, typetwo, typethree
            FROM article
        """
        order_clause = " ORDER BY createdate DESC, id DESC"

        limit_raw = request.args.get('limit')
        if limit_raw is not None:
            try:
                limit = int(limit_raw)
                offset = int(request.args.get('offset', 0))
            except (TypeError, ValueError):
                return jsonify({'code': 400, 'msg': '分页参数必须为整数'})
            if limit < 1 or limit > 1000 or offset < 0:
                return jsonify({'code': 400, 'msg': '分页参数不合法'})
            result = SQLHelper.Fetchalldict(
                base_sql + where_clause + order_clause + " LIMIT %s OFFSET %s",
                *(params + [limit, offset])
            )
        else:
            # 兼容旧调用：不传 limit 时返回全部筛选结果
            result = SQLHelper.Fetchalldict(base_sql + where_clause + order_clause, *params)

        if not isinstance(result, list):
            result = []

        for record in result:
            if isinstance(record.get('createdate'), datetime.datetime):
                record['createdate'] = record['createdate'].strftime('%Y-%m-%d %H:%M:%S')

        stats_result = SQLHelper.Fetchonedict("""
            SELECT
                COUNT(*) AS total,
                COUNT(DISTINCT department) AS departments,
                COUNT(DISTINCT author) AS authors
            FROM article
            WHERE partyreview = 2
        """)
        stats = {
            'total': int(stats_result.get('total', 0)) if stats_result else 0,
            'departments': int(stats_result.get('departments', 0)) if stats_result else 0,
            'authors': int(stats_result.get('authors', 0)) if stats_result else 0,
        }

        department_rows = SQLHelper.Fetchalldict("""
            SELECT DISTINCT department FROM article
            WHERE partyreview = 2 AND department IS NOT NULL AND department <> ''
            ORDER BY department
        """)
        departments = (
            [row['department'] for row in department_rows]
            if isinstance(department_rows, list)
            else []
        )

        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result,
            'total': total,
            'stats': stats,
            'departments': departments,
        })
    except Exception as e:
        current_app.logger.error(f"[manage][getpartyrejectnews]获取党委审核不通过的素材时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试'
        })

@api.route('/resetpartyreview',methods=['POST'])
@auth.login_required
def resetpartyreview():
    """
    重置党办审核状态,用于党办驳回后再次提交审核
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
        description: 素材id（UUID格式）
    """
    try:
        if g.user['role'] != 'Ideological':
            return jsonify({'code': 403, 'msg': '无权限访问'})
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'msg': '请求参数不能为空'})
        article_id = data.get('id')
        if not article_id or not isinstance(article_id, str):
            return jsonify({'code': 400, 'msg': 'id参数错误'})
        try:
            article_id = str(uuid.UUID(article_id.strip()))
        except (TypeError, ValueError, AttributeError):
            return jsonify({'code': 400, 'msg': 'id必须是有效的UUID格式'})
        conn, cursor = SQLHelper.open()
        sql = "UPDATE article SET partyreview = 0 WHERE id = %s"
        cursor.execute(sql, (article_id,))
        if cursor.rowcount > 0:
            conn.commit()
            return jsonify({'code': 200, 'msg': '提交成功'})
        else:
            conn.rollback()
            return jsonify({'code': 500, 'msg': '提交失败'})
    except Exception as e:
        current_app.logger.error(f"[manage][resetpartyreview]重置党办审核状态时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试'
        })

@api.route('/getsubmissionstatus', methods=['GET'])
def getsubmissionstatus():
    """
    获取在线投稿功能状态（公开接口）
    ---
    tags:
      - 管理模块
    responses:
      200:
        description: 返回在线投稿功能开关状态
    """
    try:
        result = SQLHelper.Fetchonedict(
            "SELECT submission_enabled, updated_at FROM site_settings WHERE id = 1"
        )
        enabled = bool(result.get('submission_enabled')) if result else False
        updated_at = None
        if result and result.get('updated_at'):
            updated = result['updated_at']
            if isinstance(updated, datetime.datetime):
                updated_at = updated.strftime('%Y-%m-%d %H:%M:%S')
            else:
                updated_at = str(updated)
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': {
                'submission_enabled': enabled,
                'updated_at': updated_at,
            },
        })
    except Exception as e:
        current_app.logger.error(
            f"[manage][getsubmissionstatus]获取在线投稿状态时服务器内部错误: {str(e)},IP:{get_client_ip()}"
        )
        return jsonify({'code': 500, 'msg': '获取在线投稿状态失败'})


@api.route('/setsubmissionstatus', methods=['POST'])
@auth.login_required
def setsubmissionstatus():
    """
    设置在线投稿功能是否可用（仅思政部 Ideological 角色可操作）
    ---
    tags:
      - 管理模块
    security:
      - basicAuth: []
    parameters:
      - name: enabled
        in: body
        type: boolean
        required: true
        description: 是否开启在线投稿功能
    """
    try:
        if not g.get('user') or g.user.get('role') != 'Ideological':
            return jsonify({'code': 403, 'msg': '无权限设置在线投稿功能'})

        data = request.get_json()
        if not data or not isinstance(data, dict) or not isinstance(data.get('enabled'), bool):
            return jsonify({'code': 400, 'msg': 'enabled参数必须为布尔值'})

        enabled = data['enabled']
        updated_by = g.user.get('uid')
        conn, cursor = SQLHelper.open()
        try:
            cursor.execute("""
                INSERT INTO site_settings (id, submission_enabled, updated_at, updated_by)
                VALUES (1, %s, CURRENT_TIMESTAMP, %s)
                ON CONFLICT (id) DO UPDATE SET
                    submission_enabled = EXCLUDED.submission_enabled,
                    updated_at = CURRENT_TIMESTAMP,
                    updated_by = EXCLUDED.updated_by
                RETURNING submission_enabled, updated_at
            """, (enabled, updated_by))
            row = cursor.fetchone()
            conn.commit()
            updated_at = None
            if row and row.get('updated_at'):
                updated = row['updated_at']
                if isinstance(updated, datetime.datetime):
                    updated_at = updated.strftime('%Y-%m-%d %H:%M:%S')
                else:
                    updated_at = str(updated)
            return jsonify({
                'code': 200,
                'msg': '设置已保存',
                'data': {
                    'submission_enabled': bool(row.get('submission_enabled')) if row else enabled,
                    'updated_at': updated_at,
                },
            })
        except Exception as e:
            conn.rollback()
            current_app.logger.error(
                f"[manage][setsubmissionstatus]保存在线投稿设置时数据库错误: {str(e)},IP:{get_client_ip()}"
            )
            return jsonify({'code': 500, 'msg': '设置保存失败'})
        finally:
            SQLHelper.close(conn, cursor)
    except Exception as e:
        current_app.logger.error(
            f"[manage][setsubmissionstatus]设置在线投稿状态时服务器内部错误: {str(e)},IP:{get_client_ip()}"
        )
        return jsonify({'code': 500, 'msg': '设置保存失败'})


@api.route('/getsystemlog',methods=['GET'])
@auth.login_required
@roles_required(*ADMIN_ROLES)
def getsystemlog():
    """
    获取系统日志
    """
    try:
        # 正确获取flaskapi/logs目录
        log_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../logs'))
        log_path = os.path.join(log_dir, 'app.log')
        if not os.path.exists(log_path):
            # TimedRotatingFileHandler 的轮转文件名为 app.log.YYYY-MM-DD，
            # 同时兼容历史版本可能使用的 app_YYYY-MM-DD.log 命名
            candidates = []
            if os.path.isdir(log_dir):
                for filename in os.listdir(log_dir):
                    if filename.startswith('app.log.') or (
                        filename.startswith('app_') and filename.endswith('.log')
                    ):
                        full_path = os.path.join(log_dir, filename)
                        if os.path.isfile(full_path):
                            candidates.append((os.path.getmtime(full_path), full_path))
            if candidates:
                candidates.sort()
                log_path = candidates[-1][1]
            else:
                return jsonify({'code': 404, 'msg': '未找到符合格式的日志文件'})
        with open(log_path, 'r', encoding='utf-8') as f:
            log_content = f.read()
        log_lines = [line for line in log_content.split('\n') if line.strip()]
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': log_lines,
            'filename': os.path.basename(log_path),
        })
    except Exception as e:
        current_app.logger.error(f"[manage][getsystemlog]获取系统日志时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试'
        })

@api.route('/getindexsection',methods=['GET'])
def getindexsection():
    """
    获取首页专题关键词
    ---
    tags:
      - 管理模块
    """
    try:
        sql = "SELECT section_name,section_title FROM special_sections"
        result = SQLHelper.Fetchalldict(sql)
        if result is None:
            result = []
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': result
        })
    except Exception as e:
        current_app.logger.error(f"[manage][getindexsection]获取首页板块时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
        })

@api.route('/setindexsectiontitle',methods=['POST'])
@auth.login_required
def setindexsectiontitle():
    """
    设置首页专题关键词
    ---
    tags:
      - 管理模块
    security:
      - basicAuth: []
    parameters:
      - name: name
        in: body
        type: string
        required: true
        description: 板块名称
      - name: title
        in: body
        type: string
        required: true
        description: 板块标题
    """
    try:
        data = request.get_json()
        #权限验证
        if g.user['role'] != 'Ideological':
            return jsonify({'code': 403, 'msg': '无权限设置'})
        if not data:
            return jsonify({'code': 400, 'msg': '请求参数不能为空'})
        section_name = data.get('name')
        if not section_name or not isinstance(section_name, str):
            return jsonify({'code': 400, 'msg': 'name参数错误'})
        try:
            section_name = str(section_name)
        except (TypeError, ValueError):
            return jsonify({'code': 400, 'msg': 'name必须为字符串'})
        conn, cursor = SQLHelper.open()
        sql = "UPDATE special_sections SET section_title = %s WHERE section_name = %s"
        cursor.execute(sql, (data['title'], section_name))
        if cursor.rowcount > 0:
            conn.commit()
            return jsonify({'code': 200, 'msg': '设置成功'})
        else:
            conn.rollback()
            return jsonify({'code': 500, 'msg': '设置失败'})
    except Exception as e:
        current_app.logger.error(f"[manage][setindexsection]设置首页板块时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({
            'code': 500,
            'msg': '系统内部错误，请稍后重试',
        })

@api.route('/setindexsectionimage',methods=['POST'])
@auth.login_required
def setindexsectionimage():
    try:
        #权限验证
        if g.user['role'] != 'Ideological':
            return jsonify({'code': 403, 'msg': '无权限设置'})
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({'code': 400, 'msg': '没有上传文件'})
        
        file = request.files['file']
        if not file or file.filename == '':
            return jsonify({'code': 400, 'msg': '没有选择文件'})
        if 'name' not in request.form:
            return jsonify({'code':400,'msg': '没有提供文件名'})
        imagename = request.form.get('name')
        # 允许的图片类型和最大文件大小(10MB)
        allowed_extensions = {'png'} 
        max_size = 1024*1024
        
        # 检查文件名是否合法
        if not file.filename or '.' not in file.filename:
            return jsonify({'code': 400, 'msg': '文件名不合法'})
            
        # 检查文件类型
        extension = file.filename.rsplit('.', 1)[1].lower()
        if extension not in allowed_extensions:
            return jsonify({'code': 400, 'msg': '不支持的文件类型,仅支持png格式'})
            
        # 检查文件大小
        file.seek(0, 2)
        size = file.tell()
        file.seek(0)
        if size > max_size:
            return jsonify({'code': 400, 'msg': '文件大小不能超过1MB'})
        
        # 保存路径
        upload_folder = 'static/uploads/indexsection'
        try:
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder, mode=0o755)
        except OSError as e:
            current_app.logger.error(f"[manage][setindexsectionimage]上传图片时创建上传目录失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '创建上传目录失败'})
            
        filename = f"{imagename}.{extension}"
        
        # 检查文件路径是否合法
        file_path = os.path.join(upload_folder, filename)
        if not os.path.abspath(file_path).startswith(os.path.abspath(upload_folder)):
            return jsonify({'code': 400, 'msg': '非法的文件路径'})
            
        try:
            # 保存文件
            file.save(file_path)
            # 验证文件是否成功保存
            if not os.path.exists(file_path):
                return jsonify({'code': 500, 'msg': '文件保存失败'})
        except Exception as e:
            current_app.logger.error(f"[manage][setindexsectionimage]上传图片时文件保存失败: {str(e)},IP:{get_client_ip()}")
            return jsonify({'code': 500, 'msg': '文件保存失败'})
            
        # 生成URL
        image_url = f"/static/uploads/{filename}"
        # 添加操作记录
        conn, cursor = SQLHelper.open()
        sql2 = "insert into operation_record (operation_type,operation_content,operation_user,operation_ip) values (%s,%s,%s,%s);"
        params2 = ('更新首页图片', filename, g.user['realname'], get_client_ip())
        try:
            cursor.execute(sql2, params2)
            conn.commit()
        except Exception as e:
            current_app.logger.error(f"[manage][setindexsectionimage]上传图片执行SQL语句时发生错误: {str(e)},IP:{get_client_ip()}")
            conn.rollback()
        finally:
            SQLHelper.close(conn, cursor)
        return jsonify({
            'code': 200,
            'msg': '上传成功'
        })
    
    except Exception as e:
        current_app.logger.error(f"[manage][setindexsectionimage]上传图片时服务器内部错误: {str(e)},IP:{get_client_ip()}")
        return jsonify({'code': 500, 'msg': '系统内部错误，请稍后重试'})
