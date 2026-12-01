# -*- coding: utf-8 -*-
"""存档兼容层：为旧存档补齐字段，并把结构归一化到当前版本。

存档内容以 JSON 形式保存在 saves.player_data 中。玩法迭代后新增的字段
（例如事件冷却表、季度、体系状态）不能假设旧存档一定存在，因此统一在
读取入口做一次幂等的 migrate_save()。
"""
import os
import json

from game_engine_base import create_player, HIDDEN_SYSTEMS


SAVE_VERSION = 2
DEFAULT_CONTENT_VERSION = 1


def current_content_version(base=None):
    """读取内容清单版本；清单缺失时返回默认值。"""
    base = base or os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, "content", "manifest.json")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return int(json.load(fh).get("version", DEFAULT_CONTENT_VERSION))
    except (OSError, ValueError, TypeError):
        return DEFAULT_CONTENT_VERSION


def _as_int(value, default=0):
    if isinstance(value, bool):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        try:
            return int(float(value))
        except (TypeError, ValueError, OverflowError):
            return default


CORE_NUMERIC_FIELDS = (
    "体力", "智力", "魅力", "财富", "快乐", "健康", "道德",
    "意志力", "运气", "人脉", "学历", "职业声望",
)


def _normalise_attributes(player, notes, defaults):
    """把核心属性统一成整数，避免字符串/None 进入结算链导致 500。"""
    for key in CORE_NUMERIC_FIELDS:
        raw = player.get(key, 0)
        value = _as_int(raw, int(defaults.get(key, 0) or 0))
        if value != raw:
            notes.append("%s.type" % key)
        player[key] = value


def _normalise_quarter(value):
    quarter = _as_int(value, 1)
    if 1 <= quarter <= 4:
        return quarter
    return ((quarter - 1) % 4) + 1 if quarter > 0 else 1


def _normalise_systems(player, notes):
    systems = player.get("hidden_systems")
    if not isinstance(systems, dict):
        player["hidden_systems"] = {}
        notes.append("hidden_systems")
        systems = player["hidden_systems"]
    for system_id, data in list(systems.items()):
        if system_id not in HIDDEN_SYSTEMS or not isinstance(data, dict):
            systems.pop(system_id, None)
            notes.append("hidden_systems.%s" % system_id)
            continue
        data["ring"] = max(0, _as_int(data.get("ring"), 0))
        data["realm"] = min(9, max(0, _as_int(data.get("realm"), 0)))
        data["progress"] = max(0, _as_int(data.get("progress"), 0))
        if not isinstance(data.get("flags"), dict):
            data["flags"] = {}

    main_system = player.get("main_system")
    if main_system not in HIDDEN_SYSTEMS:
        if main_system is not None:
            notes.append("main_system")
        player["main_system"] = None
    secondary = player.get("secondary_system")
    if secondary not in HIDDEN_SYSTEMS:
        player["secondary_system"] = None


def _normalise_cooldown(player, notes):
    cooldown = player.get("_event_cooldown")
    if not isinstance(cooldown, dict):
        player["_event_cooldown"] = {}
        notes.append("_event_cooldown")
        return
    cleaned = {}
    for event_id, age in cooldown.items():
        if not isinstance(event_id, str) or not event_id:
            continue
        value = _as_int(age, -1)
        if value >= 0:
            cleaned[event_id] = value
    if cleaned != cooldown:
        player["_event_cooldown"] = cleaned
        notes.append("_event_cooldown.values")


def migrate_save(payload):
    """返回 (player, meta)。

    payload 既可以是 {"player": {...}, "save_version": n} 结构，也可以是
    早期版本直接保存的玩家字典。
    """
    if not isinstance(payload, dict):
        payload = {}
    source_version = _as_int(payload.get("save_version"), 1)
    raw_player = payload.get("player") if isinstance(payload.get("player"), dict) else payload
    player = dict(raw_player or {})
    notes = []

    defaults = create_player(player.get("name") or "玩家")
    for key, value in defaults.items():
        if key not in player:
            player[key] = value
            notes.append(key)

    quarter = _normalise_quarter(player.get("季度", 1))
    if player.get("季度") != quarter:
        notes.append("季度")
    player["季度"] = quarter
    player["年龄"] = max(0, _as_int(player.get("年龄"), 0))
    player["回合"] = max(0, _as_int(player.get("回合"), 0))
    player["存活"] = bool(player.get("存活", True))
    player["block_hidden"] = bool(player.get("block_hidden", False))
    _normalise_attributes(player, notes, defaults)

    for key in ("天赋", "事件记录", "选择记录", "已解锁成就", "已获得称号",
                "新闻记录", "日记记录", "疾病", "已见事件ID", "最近事件ID"):
        if not isinstance(player.get(key), list):
            player[key] = []
            notes.append(key)

    _normalise_systems(player, notes)
    _normalise_cooldown(player, notes)

    meta = {
        "save_version": SAVE_VERSION,
        "content_version": current_content_version(),
        "source_save_version": source_version,
        "migrated": source_version < SAVE_VERSION or bool(notes),
        "migration_notes": sorted(set(notes)),
    }
    return player, meta
