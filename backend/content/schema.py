# -*- coding: utf-8 -*-
"""内容层 Schema：事件字段、效果键与取值范围的唯一约定。

引擎不直接读裸 JSON 字段做判断，内容审计与单元测试都复用这里的规则。
"""
import re

ID_PATTERN = re.compile(r"^[A-Za-z0-9_.\-]+$")
PROGRESS_PLACEHOLDER = re.compile(r"^PROGRESS[+-]\d+$")

ATTR_KEYS = {
    "体力", "智力", "魅力", "财富", "快乐", "健康",
    "道德", "意志力", "学历", "职业声望", "人脉", "运气",
}
RESOURCE_KEYS = {
    "灵力值", "血渴值", "兽化值", "机械度", "灵能值",
    "神性", "魔力值", "信仰力", "异能值",
}
COUNTER_KEYS = {
    "旅行次数", "创业次数", "年龄", "社交经验", "独立值",
    "冒险_保守", "商业嗅觉", "婚姻年份", "孩子数量",
}
PROGRESS_KEYS = {"系统进度"}
RANK_KEYS = {
    "科技等级", "商业等级", "创意等级", "公务员等级",
    "体育等级", "创业等级", "最高职业等级",
}
TEXT_KEYS = {"当前职业", "当前职业路径", "最高职业路径", "兼职类型", "当前系统"}
BOOL_KEYS = {
    "兼职中", "待选择职业", "有配偶", "兼职转正机会",
    "有孩子", "转行",
}

NUMERIC_KEYS = ATTR_KEYS | RESOURCE_KEYS | COUNTER_KEYS | PROGRESS_KEYS | RANK_KEYS
EFFECT_KEYS = NUMERIC_KEYS | TEXT_KEYS | BOOL_KEYS

MIN_AGE = 0
MAX_AGE = 500
MAX_EFFECT_ABS = 200
MAX_CHOICES = 8


def _issue(level, code, event_id, message):
    return {"level": level, "code": code, "event": event_id, "message": message}


def validate_event(event, where="", require_age=True):
    """校验单个事件，返回问题列表（空列表表示通过）。"""
    problems = []
    if not isinstance(event, dict):
        return [_issue("error", "event_type", where, "事件必须是对象")]

    eid = event.get("id")
    label = eid if isinstance(eid, str) and eid else (where or "<unknown>")
    if not isinstance(eid, str) or not eid:
        problems.append(_issue("error", "id_missing", label, "缺少事件 id"))
    elif not ID_PATTERN.match(eid):
        problems.append(_issue("error", "id_format", label,
                               "id 只能包含字母、数字、下划线、点和短横线"))

    for field in ("title", "desc"):
        value = event.get(field)
        if not isinstance(value, str) or not value.strip():
            problems.append(_issue("error", field + "_missing", label, "缺少非空 " + field))

    if require_age:
        min_age, max_age = event.get("min_age"), event.get("max_age")
        for name, value in (("min_age", min_age), ("max_age", max_age)):
            if not isinstance(value, int) or isinstance(value, bool):
                problems.append(_issue("error", "age_type", label, name + " 必须是整数"))
        if isinstance(min_age, int) and isinstance(max_age, int) and not isinstance(min_age, bool):
            if min_age < MIN_AGE or max_age > MAX_AGE:
                problems.append(_issue("error", "age_range", label,
                                       "年龄区间超出 %d-%d" % (MIN_AGE, MAX_AGE)))
            if min_age > max_age:
                problems.append(_issue("error", "age_order", label, "min_age 大于 max_age"))

    weight = event.get("weight")
    if weight is not None:
        if not isinstance(weight, (int, float)) or isinstance(weight, bool) or not (1 <= weight <= 100):
            problems.append(_issue("error", "weight_range", label, "weight 必须在 1-100"))

    tags = event.get("tags")
    if tags is not None and (not isinstance(tags, list) or any(not isinstance(t, str) for t in tags)):
        problems.append(_issue("error", "tags_type", label, "tags 必须是字符串列表"))

    choices = event.get("choices")
    if not isinstance(choices, list) or not choices:
        problems.append(_issue("error", "choices_empty", label, "事件至少需要一个选项"))
        return problems
    if len(choices) > MAX_CHOICES:
        problems.append(_issue("error", "choices_too_many", label,
                               "选项数超过 %d" % MAX_CHOICES))

    for index, choice in enumerate(choices):
        if not isinstance(choice, dict):
            problems.append(_issue("error", "choice_type", label, "选项 %d 不是对象" % index))
            continue
        text = choice.get("text")
        if not isinstance(text, str) or not text.strip():
            problems.append(_issue("error", "choice_text", label, "选项 %d 缺少 text" % index))
        effects = choice.get("effects")
        if effects is None:
            continue
        if not isinstance(effects, dict):
            problems.append(_issue("error", "effects_type", label,
                                   "选项 %d 的 effects 不是对象" % index))
            continue
        for key, value in effects.items():
            if key not in EFFECT_KEYS:
                problems.append(_issue("error", "effect_key", label,
                                       "选项 %d 使用了未注册的效果键 %s" % (index, key)))
                continue
            if key in TEXT_KEYS:
                if not isinstance(value, str):
                    problems.append(_issue("error", "effect_value", label,
                                           "%s 的值必须是字符串" % key))
            elif key in BOOL_KEYS:
                if not isinstance(value, (bool, int)):
                    problems.append(_issue("error", "effect_value", label,
                                           "%s 的值必须是布尔值" % key))
            else:
                if isinstance(value, str) and PROGRESS_PLACEHOLDER.match(value):
                    continue
                if not isinstance(value, (int, float)) or isinstance(value, bool):
                    problems.append(_issue("error", "effect_value", label,
                                           "%s 的值必须是数字" % key))
                elif abs(value) > MAX_EFFECT_ABS:
                    problems.append(_issue("error", "effect_range", label,
                                           "%s 的单次数值 %s 超过 %d" % (key, value, MAX_EFFECT_ABS)))

        chain = choice.get("chain")
        if chain is not None:
            if not isinstance(chain, dict):
                problems.append(_issue("error", "chain_type", label,
                                       "选项 %d 的 chain 不是对象" % index))
            else:
                next_id = chain.get("next_event")
                if not isinstance(next_id, str) or not next_id:
                    problems.append(_issue("error", "chain_next", label,
                                           "选项 %d 的 chain 缺少 next_event" % index))
                delay = chain.get("delay_years", 3)
                if not isinstance(delay, int) or isinstance(delay, bool) or not (1 <= delay <= 20):
                    problems.append(_issue("error", "chain_delay", label,
                                           "选项 %d 的 delay_years 必须在 1-20" % index))

    prereqs = event.get("prerequisites")
    if prereqs is not None and (not isinstance(prereqs, list)
                                or any(not isinstance(p, str) for p in prereqs)):
        problems.append(_issue("error", "prereq_type", label, "prerequisites 必须是字符串列表"))
    return problems


def validate_events(events, source="", require_age=True, known_ids=None):
    """批量校验，并检查 ID 唯一性与前置引用；返回问题列表。"""
    problems = []
    ids = set()
    duplicates = set()
    for index, event in enumerate(events):
        where = "%s[%d]" % (source or "events", index)
        problems.extend(validate_event(event, where=where, require_age=require_age))
        eid = event.get("id") if isinstance(event, dict) else None
        if not isinstance(eid, str) or not eid:
            continue
        if eid in ids:
            duplicates.add(eid)
        ids.add(eid)
    for eid in sorted(duplicates):
        problems.append(_issue("error", "id_duplicate", eid, "事件 id 重复"))

    reference_pool = set(known_ids) if known_ids is not None else ids
    for event in events:
        if not isinstance(event, dict):
            continue
        eid = event.get("id") or "<unknown>"
        for prereq in event.get("prerequisites") or []:
            if isinstance(prereq, str) and prereq not in reference_pool:
                problems.append(_issue("error", "prereq_missing", eid,
                                       "前置事件不存在：%s" % prereq))
        next_id = event.get("next_event")
        if isinstance(next_id, str) and next_id and next_id not in reference_pool:
            problems.append(_issue("error", "next_missing", eid,
                                   "后续事件不存在：%s" % next_id))
        for choice in event.get("choices") or []:
            chain = choice.get("chain") if isinstance(choice, dict) else None
            if isinstance(chain, dict):
                target = chain.get("next_event")
                if isinstance(target, str) and target and target not in reference_pool:
                    problems.append(_issue("error", "chain_missing", eid,
                                           "事件链目标不存在：%s" % target))
    return problems
