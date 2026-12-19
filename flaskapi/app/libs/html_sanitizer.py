#!/usr/bin/env python3
# -*- coding:utf-8 -*-
"""服务端 HTML 白名单清洗，防止投稿正文在后台预览或前台渲染时触发存储型 XSS。"""

import bleach
from bleach.css_sanitizer import CSSSanitizer

ALLOWED_TAGS = [
    'p', 'br', 'div', 'span', 'strong', 'b', 'em', 'i', 'u', 's', 'del', 'ins',
    'sub', 'sup', 'blockquote', 'pre', 'code', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'ul', 'ol', 'li', 'dl', 'dt', 'dd', 'a', 'img', 'video', 'source', 'track',
    'figure', 'figcaption', 'table', 'thead', 'tbody', 'tfoot', 'tr', 'th', 'td',
    'caption', 'colgroup', 'col', 'hr', 'mark', 'small',
]

ALLOWED_ATTRIBUTES = {
    '*': ['class', 'style', 'title'],
    'a': ['href', 'title', 'rel'],
    'img': ['src', 'alt', 'title', 'width', 'height', 'loading'],
    'video': [
        'src', 'poster', 'controls', 'preload', 'width', 'height',
        'playsinline', 'muted', 'loop',
    ],
    'source': ['src', 'type'],
    'track': ['src', 'kind', 'srclang', 'label', 'default'],
    'table': ['border', 'cellpadding', 'cellspacing', 'width'],
    'th': ['colspan', 'rowspan', 'scope', 'align', 'valign'],
    'td': ['colspan', 'rowspan', 'align', 'valign'],
    'col': ['span', 'width'],
    'ol': ['start', 'type'],
    'li': ['value'],
}

ALLOWED_PROTOCOLS = ['http', 'https', 'mailto', 'tel']

_CSS_SANITIZER = CSSSanitizer(
    allowed_css_properties=[
        'color', 'background-color', 'text-align', 'font-size', 'font-family',
        'font-weight', 'font-style', 'line-height', 'text-decoration', 'text-indent',
        'letter-spacing', 'margin', 'margin-top', 'margin-right', 'margin-bottom',
        'margin-left', 'padding', 'padding-top', 'padding-right', 'padding-bottom',
        'padding-left', 'border', 'border-width', 'border-style', 'border-color',
        'border-radius', 'width', 'height', 'max-width', 'min-width', 'display',
        'vertical-align', 'white-space', 'word-break', 'list-style-type', 'float',
        'clear',
    ]
)


def sanitize_rich_html(value):
    """仅保留白名单标签、属性和安全链接协议；脚本、事件属性、iframe 等会被移除。"""
    if not isinstance(value, str) or not value.strip():
        return ''
    return bleach.clean(
        value,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=True,
        strip_comments=True,
        css_sanitizer=_CSS_SANITIZER,
    )


def sanitize_plain_text(value):
    """用于标题、简介等按纯文本展示的字段，剔除所有 HTML 标签。"""
    if value is None:
        return ''
    return bleach.clean(
        str(value),
        tags=[],
        attributes={},
        strip=True,
        strip_comments=True,
    ).strip()
