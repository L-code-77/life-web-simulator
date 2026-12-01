import random, os, sys

if getattr(sys, "frozen", False):
    _base = os.path.join(sys._MEIPASS, "backend")
else:
    _base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from content.loader import load_content

try:
    _data = load_content(_base)
except FileNotFoundError:
    _data = load_content(os.getcwd())

CHILDHOOD_EVENTS = _data.get("childhood", [])
SCHOOL_EVENTS = _data.get("school", [])
TEEN_EVENTS = _data.get("teen", [])
COLLEGE_EVENTS = _data.get("college", [])
WORK_EVENTS = _data.get("work", [])
MIDDLE_EVENTS = _data.get("middle", [])
ELDERLY_EVENTS = _data.get("elderly", [])
OLD_EVENTS = _data.get("old", [])
CHAIN_EVENTS = _data.get("chains", [])
STAGE_EVENTS = {int(age): event for age, event in (_data.get("stage_events") or {}).items()}
SYSTEM_FALLBACK_TEMPLATES = _data.get("system_fallbacks") or {}
if not STAGE_EVENTS or len(SYSTEM_FALLBACK_TEMPLATES) < 9:
    raise RuntimeError("内容分片缺失：backend/content 未正确打包或加载")

ALL_EVENTS_BY_AGE = {
    "CHILDHOOD_EVENTS": CHILDHOOD_EVENTS,
    "SCHOOL_EVENTS": SCHOOL_EVENTS,
    "TEEN_EVENTS": TEEN_EVENTS,
    "COLLEGE_EVENTS": COLLEGE_EVENTS,
    "WORK_EVENTS": WORK_EVENTS,
    "MIDDLE_EVENTS": MIDDLE_EVENTS,
    "ELDERLY_EVENTS": ELDERLY_EVENTS,
    "OLD_EVENTS": OLD_EVENTS,
}
# ADVENTURE_EVENTS = []  # removed, was empty dead code

def _type_matches(event_type, target_type):
    if target_type is None:
        return True
    if target_type == "major":
        return event_type in ("major", "main")
    return event_type == target_type

def _check_prerequisites(event, completed_events):
    """仅检查事件 ID 前置；年龄/职业/体系/flag 由 check_event_requirements 负责。"""
    prereqs = event.get("prerequisites", [])
    if not prereqs:
        return True
    return all(p in completed_events for p in prereqs)


def _flag_enabled(player, flag):
    builtin = {
        "未婚": lambda p: not p.get("有配偶", False),
        "已婚": lambda p: bool(p.get("有配偶", False)),
        "有子女": lambda p: bool(p.get("有孩子", False)),
    }
    if flag in builtin:
        return builtin[flag](player or {})
    flags = (player or {}).get("flags") or {}
    if isinstance(flags, dict):
        return bool(flags.get(flag))
    return flag in flags


def check_event_requirements(event, player=None, completed_events=None):
    """统一前置条件语义：事件 ID、年龄、职业、体系/境界、flag 分开检查。

    prerequisites   -> 已完成事件 ID 列表
    requires_age    -> {"min": int, "max": int}
    requires_career -> {"path": str, "min_level": int} 或路径列表
    requires_system -> 体系 ID 或体系 ID 列表
    requires_realm  -> {"system": str, "min": int} 或 int（配合当前主体系）
    requires_flags  -> 需要全部为真的 flag 列表
    """
    player = player or {}
    completed_events = completed_events or set()
    if not _check_prerequisites(event, completed_events):
        return False

    age_req = event.get("requires_age")
    if isinstance(age_req, dict):
        age = player.get("年龄", 0)
        if "min" in age_req and age < age_req["min"]:
            return False
        if "max" in age_req and age > age_req["max"]:
            return False

    career_req = event.get("requires_career")
    if career_req:
        if isinstance(career_req, str):
            if player.get("当前职业路径", "") != career_req:
                return False
        elif isinstance(career_req, list):
            if player.get("当前职业路径", "") not in career_req:
                return False
        elif isinstance(career_req, dict):
            path = career_req.get("path", "")
            if path and player.get("当前职业路径", "") != path:
                return False
            need = int(career_req.get("min_level", 0))
            level = player.get((path or player.get("当前职业路径", "")) + "等级", 0)
            if level < need:
                return False

    system_req = event.get("requires_system")
    if system_req:
        allowed = [system_req] if isinstance(system_req, str) else list(system_req)
        if player.get("main_system") not in allowed:
            return False

    realm_req = event.get("requires_realm")
    if realm_req:
        if isinstance(realm_req, int):
            sys_name = player.get("main_system")
            need = realm_req
        else:
            sys_name = realm_req.get("system") or player.get("main_system")
            need = int(realm_req.get("min", 0))
        if not sys_name or player.get("main_system") != sys_name:
            return False
        realm = (player.get("hidden_systems") or {}).get(sys_name, {}).get("realm", 0)
        if realm < need:
            return False

    flags = event.get("requires_flags") or []
    if flags and not all(_flag_enabled(player, f) for f in flags):
        return False
    return True


def realm_tier_matches(event, player):
    """境界分层标签只约束九大体系模板事件，不影响普通隐藏事件。"""
    tags = event.get("tags") or []
    tier = None
    for name in ("low_realm", "mid_realm", "high_realm"):
        if name in tags:
            tier = name
            break
    if not tier:
        return True
    main = (player or {}).get("main_system")
    if not main:
        return False
    realm = ((player or {}).get("hidden_systems") or {}).get(main, {}).get("realm", 0)
    if tier == "low_realm":
        return realm < 3
    if tier == "mid_realm":
        return 3 <= realm < 6
    return realm >= 6


def get_event_by_id(event_id):
    return _EVENT_INDEX.get(event_id)


def get_random_event(age, luck=50, exclude=None, event_type=None, first_time_only_ids=None,
                     completed_events=None, player=None):
    if exclude is None: exclude = set()
    if first_time_only_ids is None: first_time_only_ids = set()
    if completed_events is None: completed_events = set()
    if age <= 6: pool = CHILDHOOD_EVENTS
    elif age <= 12: pool = SCHOOL_EVENTS
    elif age <= 18: pool = TEEN_EVENTS
    elif age <= 22: pool = COLLEGE_EVENTS
    elif age <= 35: pool = WORK_EVENTS
    elif age <= 50: pool = MIDDLE_EVENTS
    elif age <= 65: pool = ELDERLY_EVENTS
    else: pool = OLD_EVENTS

    def _eligible(e, respect_seen=True):
        _repeatable = "repeatable" in (e.get("tags") or [])
        if respect_seen and e.get("id") in exclude and not _repeatable:
            return False
        # 冷却：普通事件 10 年、可重复事件 3 年内不再下发
        if respect_seen:
            _cd = (player or {}).get("_event_cooldown") or {}
            _last = _cd.get(e.get("id"))
            if _last is not None:
                _span = 3 if _repeatable else 10
                if age - _last < _span:
                    return False
        if respect_seen and e.get("is_first_time") and e.get("id") in first_time_only_ids:
            return False
        if not (e.get("min_age", 0) <= age <= e.get("max_age", 200)):
            return False
        if not _type_matches(e.get("type", "major"), event_type):
            return False
        return check_event_requirements(e, player, completed_events)

    available = [e for e in pool if _eligible(e, True)]
    if not available:
        # 放宽“已见过”限制，但绝不绕过前置条件
        available = [e for e in pool if _eligible(e, False)]
    if not available:
        return {"id":"fb","title":"平静的日子","desc":"这段日子没有什么特别的事情发生。","choices":[{"text":"安稳度过","effects":{"快乐":1}}],"min_age":0,"max_age":200,"tags":[],"weight":1}

    weights = []
    for e in available:
        w = e.get("weight", 5)
        has_neg = False
        for ch in e.get("choices", []):
            for v in ch.get("effects", {}).values():
                if isinstance(v, (int, float)) and v < 0:
                    has_neg = True
                    break
            if has_neg:
                break
        if age < 18:
            w = w * (0.5 if has_neg else 1.5)
        elif age >= 50:
            w = w * (1.5 if has_neg else 0.7)
        else:
            w = w * (0.9 if has_neg else 1.1)
        weights.append(max(0.1, w))
    return random.choices(available, weights=weights, k=1)[0]

HIDDEN_EVENTS = _data.get('hidden', [])

_ALL_EVENT_POOLS = (CHILDHOOD_EVENTS, SCHOOL_EVENTS, TEEN_EVENTS, COLLEGE_EVENTS,
                    WORK_EVENTS, MIDDLE_EVENTS, ELDERLY_EVENTS, OLD_EVENTS,
                    HIDDEN_EVENTS, CHAIN_EVENTS)
_EVENT_INDEX = {e.get('id'): e for pool in _ALL_EVENT_POOLS for e in pool if e.get('id')}

