#! /usr/bin/env python3
#-*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2025/6/7 10:00

import ipaddress
from flask import request, current_app


def _parse_ip(value):
    try:
        return str(ipaddress.ip_address(str(value).strip()))
    except (ValueError, TypeError):
        return None


def _trusted_proxy_networks():
    networks = []
    for item in current_app.config.get('TRUSTED_PROXIES') or []:
        try:
            networks.append(ipaddress.ip_network(str(item).strip(), strict=False))
        except ValueError:
            current_app.logger.warning(f'忽略非法的可信代理配置: {item}')
    return networks


def _is_trusted_proxy(ip_text, networks):
    try:
        address = ipaddress.ip_address(ip_text)
        return any(address in network for network in networks)
    except ValueError:
        return False


def get_client_ip():
    """
    获取客户端 IP。

    只有直接连接方属于 TRUSTED_PROXIES 时才读取代理头：
    - X-Forwarded-For 从右向左查找第一个非可信代理地址，避免客户端伪造首段地址
    - 其次读取 X-Real-IP
    - 其他情况直接使用 request.remote_addr
    支持 IPv4 和 IPv6，非法值安全回退为 0.0.0.0。
    """
    try:
        peer = _parse_ip(request.remote_addr or '') or '0.0.0.0'
        networks = _trusted_proxy_networks()
        if not networks or not _is_trusted_proxy(peer, networks):
            return peer

        forwarded = request.headers.get('X-Forwarded-For') or ''
        if forwarded:
            candidates = [_parse_ip(part) for part in forwarded.split(',')]
            # 右侧是离当前服务最近的代理写入的地址，优先选择最右侧非可信地址
            for candidate in reversed(candidates):
                if candidate and not _is_trusted_proxy(candidate, networks):
                    return candidate
            for candidate in candidates:
                if candidate:
                    return candidate

        real_ip = _parse_ip(request.headers.get('X-Real-IP'))
        if real_ip:
            return real_ip
        return peer
    except Exception as e:
        current_app.logger.error(f'获取客户端IP失败: {str(e)}')
        return '0.0.0.0'
