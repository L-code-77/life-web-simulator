# -*- coding: utf-8 -*-
"""服务端事件登记表。

下发给前端的事件会在这里登记一个一次性 token；客户端提交选择时只回传 token，
服务端用登记表里的原始事件结算，避免前端伪造 event/effects 改变游戏结果。

单机本地运行，采用内存表 + TTL：服务重启后旧 token 失效，前端会重新拉取事件。
"""
import copy
import secrets
import threading
import time

_TTL_SECONDS = 1800
_MAX_ENTRIES = 400

_lock = threading.Lock()
_store = {}
_inflight = set()


def issue_event(event):
    """登记事件并返回 token；event 为空时返回 None。"""
    if not isinstance(event, dict):
        return None
    token = secrets.token_urlsafe(16)
    now = time.time()
    with _lock:
        expired = [key for key, (_, exp) in _store.items() if exp < now]
        for key in expired:
            _store.pop(key, None)
        if len(_store) >= _MAX_ENTRIES:
            for key in list(_store)[: _MAX_ENTRIES // 4]:
                _store.pop(key, None)
        _store[token] = (copy.deepcopy(event), now + _TTL_SECONDS)
    return token


def resolve_event(token):
    """按 token 取回事件；token 一次性使用，重复提交返回 None。"""
    if not token:
        return None
    now = time.time()
    with _lock:
        entry = _store.pop(token, None)
        if not entry:
            return None
        event, expires_at = entry
        if expires_at < now:
            return None
        return event


def claim_event(token):
    """原子领取事件，用于“先校验、成功后再消费”的提交流程。

    领取后 token 进入 in-flight 状态，重复请求无法再次领取；若结算失败，
    调用 release_event 放回，避免因非法选项或参数错误白白丢失事件。
    """
    if not token:
        return None
    now = time.time()
    with _lock:
        entry = _store.get(token)
        if not entry or token in _inflight:
            return None
        event, expires_at = entry
        if expires_at < now:
            _store.pop(token, None)
            return None
        _inflight.add(token)
        return copy.deepcopy(event)


def release_event(token):
    """结算失败时释放领取状态，保留 token 供玩家重新选择。"""
    if not token:
        return
    with _lock:
        _inflight.discard(token)


def consume_event(token):
    """结算成功后彻底消费 token。"""
    if not token:
        return False
    with _lock:
        _inflight.discard(token)
        return _store.pop(token, None) is not None
