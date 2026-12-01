# -*- coding: utf-8 -*-
"""内容审计：Schema、唯一性、引用完整性与内容质量。

run_audit() 返回结构化报告，CLI 与单元测试共用同一套规则。
"""
import collections
import os

from content.loader import load_content, render_system_fallbacks
from content.schema import validate_events

SECTIONS = [
    "childhood", "school", "teen", "college", "work",
    "middle", "elderly", "old", "hidden", "chains",
]
SYSTEM_IDS = {"cultivation", "vampire", "beast", "mech", "spirit",
              "art", "magic", "psychic", "faith"}
CAREER_PATHS = {"科技", "商业", "创意", "公务员", "体育", "创业"}
AGE_BANDS = [(0, 2), (3, 6), (7, 12), (13, 18), (19, 22),
             (23, 30), (31, 45), (46, 60), (61, 75), (76, 500)]


def _backend_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def collect_events(data):
    """把主文件、阶段事件、体系兜底模板统一成三组可校验的事件列表。"""
    main = []
    for section in SECTIONS:
        for event in data.get(section) or []:
            item = dict(event)
            item["_section"] = section
            main.append(item)

    stage = []
    for age, event in (data.get("stage_events") or {}).items():
        item = dict(event)
        item.setdefault("id", "stage_%s" % age)
        stage.append(item)

    fallback = []
    for system_id, events in (data.get("system_fallbacks") or {}).items():
        fallback.extend(render_system_fallbacks(
            {system_id: events}, system_id, "*", system_id, 20))
    return {"main": main, "stage": stage, "fallback": fallback}


def _check_requirements(events):
    problems = []
    for event in events:
        eid = event.get("id") or "<unknown>"
        system_req = event.get("requires_system")
        if system_req:
            allowed = [system_req] if isinstance(system_req, str) else list(system_req)
            for system_id in allowed:
                if system_id not in SYSTEM_IDS:
                    problems.append({"level": "error", "code": "system_unknown",
                                     "event": eid, "message": "未知体系：%s" % system_id})
        career_req = event.get("requires_career")
        if career_req:
            if isinstance(career_req, str):
                paths = [career_req]
            elif isinstance(career_req, list):
                paths = list(career_req)
            else:
                paths = [career_req.get("path", "")] if career_req.get("path") else []
            for path in paths:
                if path and path not in CAREER_PATHS:
                    problems.append({"level": "error", "code": "career_unknown",
                                     "event": eid, "message": "未知职业路径：%s" % path})
    return problems


def _quality_warnings(events):
    warnings = []
    titles = collections.defaultdict(list)
    descs = collections.defaultdict(list)
    for event in events:
        titles[event.get("title")].append(event.get("id"))
        descs[event.get("desc")].append(event.get("id"))
    for title, ids in titles.items():
        if len(ids) > 1:
            warnings.append({"level": "warn", "code": "title_duplicate",
                             "event": ids[0],
                             "message": "标题重复 %d 次：%s" % (len(ids), title)})
    for desc, ids in descs.items():
        if len(ids) > 1:
            warnings.append({"level": "warn", "code": "desc_duplicate",
                             "event": ids[0], "message": "描述完全重复：%s" % desc[:20]})
    for event in events:
        if len(event.get("choices") or []) == 1:
            warnings.append({"level": "warn", "code": "single_choice",
                             "event": event.get("id"), "message": "只有一个选项"})
        if "tags" not in event:
            warnings.append({"level": "warn", "code": "tags_missing",
                             "event": event.get("id"), "message": "缺少 tags"})
        if "weight" not in event:
            warnings.append({"level": "warn", "code": "weight_missing",
                             "event": event.get("id"), "message": "缺少 weight"})
    return warnings


def _stats(events):
    bands = collections.OrderedDict()
    for low, high in AGE_BANDS:
        bands["%d-%d" % (low, high)] = sum(
            1 for e in events
            if e.get("min_age", 0) <= high and e.get("max_age", 0) >= low)
    choice_counts = collections.Counter(len(e.get("choices") or []) for e in events)
    return {
        "age_bands": bands,
        "choices": dict(sorted(choice_counts.items())),
        "sections": {s: len([e for e in events if e.get("_section") == s]) for s in SECTIONS},
    }


def run_audit(data=None):
    data = load_content(_backend_root()) if data is None else data
    groups = collect_events(data)
    all_ids = {e.get("id") for group in groups.values() for e in group if e.get("id")}

    errors = []
    errors += validate_events(groups["main"], "life", require_age=True, known_ids=all_ids)
    errors += validate_events(groups["stage"], "stage", require_age=False, known_ids=all_ids)
    errors += validate_events(groups["fallback"], "fallback", require_age=False, known_ids=all_ids)
    errors += _check_requirements(groups["main"])

    return {
        "counts": {key: len(value) for key, value in groups.items()},
        "errors": errors,
        "warnings": _quality_warnings(groups["main"]),
        "stats": _stats(groups["main"]),
    }
