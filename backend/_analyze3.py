# -*- coding: utf-8 -*-
"""模拟：纯事件直接应用后，属性会涨到多少"""
import sys, random, json
sys.path.insert(0, ".")

from game_engine import GameEngine
from game_engine_base import ATTR_NATURAL_CAPS

print("=== 模拟：去掉所有隐藏修改后，纯事件收益推演 ===")
print()

# 跑10局，记录每局结束时的属性值
all_results = []
for seed in range(10):
    random.seed(seed)
    e = GameEngine()
    p = e.start_new_game("T")
    max_vals = {k: 50 for k in ATTR_NATURAL_CAPS}
    
    while p.get("存活", True) and p.get("年龄", 0) < 100:
        ev = e.get_event()
        if ev and "choices" in ev and len(ev["choices"]) > 0:
            # 用_actual_effects的数据（现在即原始effects）
            eff = ev["choices"][0].get("effects", {})
            for attr, val in eff.items():
                if isinstance(val, (int, float)) and attr in ATTR_NATURAL_CAPS:
                    cv = p.get(attr, 50)
                    nv = max(0, cv + val)
                    p[attr] = nv
                    if nv > max_vals[attr]:
                        max_vals[attr] = nv
        e.advance_age(1)
    
    # 记录死亡时的最终属性
    final = {}
    for attr in ATTR_NATURAL_CAPS:
        final[attr] = p.get(attr, 50)
    final["年龄"] = p.get("年龄", 0)
    all_results.append(final)

# 汇总
print("10局模拟结果（纯事件直接应用，无修改器）：")
print()
# 找各属性的最高值、最低值、平均值
for attr in sorted(ATTR_NATURAL_CAPS.keys()):
    vals = [r[attr] for r in all_results]
    avg = sum(vals) / len(vals)
    cap = ATTR_NATURAL_CAPS[attr]
    hit_cap = sum(1 for v in vals if v >= cap)
    print("  %s: 平均%.0f  (范围%d-%d)  上限%d  顶满%d/10局" % (attr, avg, min(vals), max(vals), cap, hit_cap))

ages = [r["年龄"] for r in all_results]
print("  寿命: 平均%.0f (范围%d-%d)" % (sum(ages)/len(ages), min(ages), max(ages)))

print()
# 统计几岁开始属性顶满
print("=== 各属性首次达到上限的年龄 ===")
random.seed(0)
e = GameEngine()
p = e.start_new_game("T")
first_cap = {}
for attr in ATTR_NATURAL_CAPS:
    first_cap[attr] = None
while p.get("存活", True) and p.get("年龄", 0) < 100:
    ev = e.get_event()
    if ev and "choices" in ev and len(ev["choices"]) > 0:
        eff = ev["choices"][0].get("effects", {})
        for attr, val in eff.items():
            if isinstance(val, (int, float)) and attr in ATTR_NATURAL_CAPS:
                cv = p.get(attr, 50)
                nv = max(0, cv + val)
                p[attr] = nv
                if nv >= ATTR_NATURAL_CAPS[attr] and first_cap[attr] is None:
                    first_cap[attr] = p.get("年龄", 0)
    e.advance_age(1)
for attr in sorted(ATTR_NATURAL_CAPS.keys()):
    if first_cap[attr]:
        print("  %s: %d岁顶满" % (attr, first_cap[attr]))
    else:
        print("  %s: 未顶满" % attr)

import os
os.remove("_analyze3.py")
