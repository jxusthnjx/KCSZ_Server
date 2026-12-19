#!/usr/bin/env python3
# -*- coding:utf-8 -*-
"""上传文件内容校验：不信任客户端提供的扩展名和 Content-Type。"""

from PIL import Image, UnidentifiedImageError


def reset_stream(file):
    try:
        file.stream.seek(0)
    except Exception:
        pass


def is_valid_image(file):
    """使用 Pillow 真正解码校验图片，拒绝伪造扩展名的非图片文件。"""
    try:
        file.stream.seek(0)
        with Image.open(file.stream) as image:
            image.verify()
        return True
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError):
        return False
    finally:
        reset_stream(file)


def is_valid_video(file, extension):
    """检查常见视频容器魔数，避免仅凭扩展名绕过类型限制。"""
    try:
        file.stream.seek(0)
        header = file.stream.read(64)
    finally:
        reset_stream(file)
    extension = (extension or '').lower()
    if extension == 'mp4':
        return b'ftyp' in header[:32]
    if extension in ('webm', 'mkv'):
        return header.startswith(b'\x1a\x45\xdf\xa3')
    if extension in ('ogv', 'ogg'):
        return header.startswith(b'OggS')
    return False
