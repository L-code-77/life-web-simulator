# -*- coding: utf-8 -*-
"""内容层加载器：读取 manifest 与分片 JSON，合并成引擎使用的结构。

* events_data.json 仍是主内容文件，路径保持不变，避免影响打包；
* stage_events.json / system_fallbacks.json 通过 manifest 追加；
* 结果按 base 目录缓存，避免每次取事件都读盘。
"""
import copy
import json
import os

_CACHE = {}


def _read_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def content_root(base):
    return os.path.join(base, "content")


def load_content(base):
    """加载并合并全部内容分片；缺失分片时降级为主文件内容。"""
    key = os.path.abspath(base)
    cached = _CACHE.get(key)
    if cached is not None:
        return cached

    main_path = os.path.join(base, "events_data.json")
    if not os.path.isfile(main_path):
        raise FileNotFoundError("events_data.json not found: %s" % main_path)

    merged = dict(_read_json(main_path))
    manifest = {}
    cdir = content_root(base)
    manifest_path = os.path.join(cdir, "manifest.json")
    if os.path.isfile(manifest_path):
        manifest = _read_json(manifest_path)
        for name in manifest.get("sources", []):
            if name == "events_data.json":
                continue
            path = os.path.join(cdir, name)
            if not os.path.isfile(path):
                continue
            part = _read_json(path)
            for key_name, value in part.items():
                if isinstance(value, list) and isinstance(merged.get(key_name), list):
                    merged[key_name] = merged[key_name] + value
                elif isinstance(value, dict) and isinstance(merged.get(key_name), dict):
                    merged[key_name].update(value)
                else:
                    merged[key_name] = value
    merged["_manifest"] = manifest
    _CACHE[key] = merged
    return merged


def render_system_fallbacks(templates, system_id, icon, name, progress):
    """把模板中的 {sys}/{icon}/{name}/PROGRESS 占位符渲染成真实事件。"""
    source = templates.get(system_id) or templates.get("cultivation") or []
    events = []
    for raw in source:
        event = copy.deepcopy(raw)
        event["id"] = str(event.get("id", "")).format(sys=system_id)
        event["title"] = str(event.get("title", "")).format(icon=icon, name=name)
        for choice in event.get("choices", []):
            effects = {}
            for key, value in (choice.get("effects") or {}).items():
                if isinstance(value, str) and value.startswith("PROGRESS"):
                    suffix = value[len("PROGRESS"):]
                    effects[key] = progress + (int(suffix) if suffix else 0)
                else:
                    effects[key] = value
            choice["effects"] = effects
        events.append(event)
    return events
