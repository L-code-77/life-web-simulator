# -*- coding: utf-8 -*-
"""数值平衡回归测试：把"事件供给 ↔ 属性上限 ↔ 派生需求"这套约束固化成断言。

覆盖三类问题：
  1. 供给结构 —— 单次数值模板、各属性终身供给是否落在上限的合理区间
  2. 容纳结构 —— 终局值是否落在上限的 40~90%，上限是否还在大量吞掉玩家收益
  3. 判定结构 —— 派生属性归一化后，普通人拿不到满级、专注玩家明显更强
"""
import os, sys, json, random, statistics
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

from game_engine import GameEngine
from game_engine_base import ATTR_NATURAL_CAPS, ATTR_HARD_CAPS, REALM_CAP_PER_REALM, apply_aging
from career_data import CAREER_PATHS, calc_derived_stats, DERIVED_SCALE
from data.systems import SYSTEM_DEFINITIONS

ATTRS = list(ATTR_NATURAL_CAPS.keys())
CAPS = dict(ATTR_NATURAL_CAPS)
CAPS.update(ATTR_HARD_CAPS)

# 单次事件效果的绝对值上限（模板约束）
SINGLE_CAP = {'体力': 8, '智力': 6, '魅力': 6, '意志力': 8, '人脉': 6,
              '快乐': 6, '道德': 8, '健康': 10, '运气': 5, '财富': 120}

LIVES = 12


def eff_cap(player, attr):
    natural = CAPS.get(attr, 100)
    ms = player.get("main_system")
    if not ms:
        return natural
    d = SYSTEM_DEFINITIONS.get(ms, {})
    realm = player.get("hidden_systems", {}).get(ms, {}).get("realm", 0)
    if attr == d.get("main_attr"):
        rm = REALM_CAP_PER_REALM["primary"]
    elif attr == d.get("secondary_attr"):
        rm = REALM_CAP_PER_REALM["secondary"]
    elif attr == d.get("weakness_attr"):
        rm = REALM_CAP_PER_REALM["weakness"]
    else:
        rm = REALM_CAP_PER_REALM["other"]
    return natural + realm * rm


def play_life(seed, greedy=None, lives_tag="b"):
    random.seed(seed)
    e = GameEngine()
    e.start_new_game("%s%d" % (lives_tag, seed))
    supply = {}
    clip = {}
    turns = 0
    while e.player.get("存活", True) and e.player.get("年龄", 0) < 110 and turns < 2000:
        ev = e.get_event()
        if not ev or not ev.get("choices"):
            break
        usable = [i for i, c in enumerate(ev["choices"]) if not c.get("disabled")]
        if not usable:
            usable = list(range(len(ev["choices"])))
        if greedy:
            idx = max(usable, key=lambda i: (ev["choices"][i].get("effects") or {}).get(greedy, 0) or 0)
        else:
            idx = random.choice(usable)
        for a, v in (ev["choices"][idx].get("effects") or {}).items():
            if a in CAPS and isinstance(v, (int, float)) and not isinstance(v, bool) and v:
                supply[a] = supply.get(a, 0) + v
        res = e.make_choice(idx)
        for a, v in (res.get("_clipped") or {}).items():
            clip[a] = clip.get(a, 0) + v
        e.advance_age(1)
        turns += 1
    return e, supply, clip


@pytest.fixture(scope="module")
def random_run():
    """缓存一次 12 局随机play的结果，避免重复模拟拖慢测试"""
    data = {"final": {a: [] for a in ATTRS}, "ratio": {a: [] for a in ATTRS},
            "supply": {}, "clip": {}, "clip_lives": [], "supply_lives": [],
            "realm": [], "ages": [], "levels": [], "careers": [], "derived": []}
    for seed in range(LIVES):
        e, supply, clip = play_life(seed)
        for a in ATTRS:
            data["final"][a].append(e.player.get(a, 0))
            data["ratio"][a].append(e.player.get(a, 0) / max(1, eff_cap(e.player, a)))
        for a, v in supply.items():
            data["supply"][a] = data["supply"].get(a, 0) + v
        for a, v in clip.items():
            data["clip"][a] = data["clip"].get(a, 0) + v
        data["ages"].append(e.player.get("年龄", 0))
        _ms = e.player.get("main_system")
        data["realm"].append(e.player.get("hidden_systems", {}).get(_ms, {}).get("realm", 0) if _ms else 0)
        data["clip_lives"].append(dict(clip))
        data["supply_lives"].append(dict(supply))
        p = e.player.get("当前职业路径", "")
        data["careers"].append(p)
        data["levels"].append(int(e.player.get(p + "等级", 0)) if p else -1)
        data["derived"].append(calc_derived_stats(e.player))
    return data


class TestEventValueTemplate:
    """事件单次数值必须落在模板内（防止个别事件把某个属性一把推满）"""

    def test_single_effect_within_template(self):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "backend", "events_data.json")
        data = json.load(open(path, encoding="utf-8"))
        bad = []
        for pool in ["childhood", "school", "teen", "college", "work", "middle", "elderly", "old"]:
            for ev in data[pool]:
                for ch in ev.get("choices", []):
                    for a, v in (ch.get("effects") or {}).items():
                        if a in SINGLE_CAP and isinstance(v, (int, float)) and not isinstance(v, bool):
                            if abs(v) > SINGLE_CAP[a]:
                                bad.append((ev.get("id"), a, v))
        assert not bad, "单次数值超出模板: %s" % bad[:8]

    def test_no_empty_effect_choice(self):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "backend", "events_data.json")
        data = json.load(open(path, encoding="utf-8"))
        empty = []
        for pool in ["childhood", "school", "teen", "college", "work", "middle", "elderly", "old"]:
            for ev in data[pool]:
                for ch in ev.get("choices", []):
                    if not ch.get("effects"):
                        empty.append((ev.get("id"), ch.get("text")))
        assert not empty, "存在空效果选项: %s" % empty[:8]


class TestCapacityStructure:
    """终局值应落在上限的合理区间，且上限不再大量吞掉玩家收益"""

    ABILITY = ["智力", "魅力", "意志力", "人脉"]
    # 体力是"消耗型"资源，临终时会被死亡判定耗尽，不能与成长型属性共用 40% 下限
    CONSUMABLE_FLOOR = {"体力": 0.20}

    def test_terminal_within_band(self, random_run):
        out = []
        for a in self.ABILITY + list(self.CONSUMABLE_FLOOR):
            m = statistics.mean(random_run["ratio"][a])
            lo = self.CONSUMABLE_FLOOR.get(a, 0.40)
            if not (lo <= m <= 0.90):
                out.append((a, round(m, 2)))
        assert not out, f"终局值超出合理区间（体力下限 20%，其余 40%）: {out}"

    def test_no_massive_top_out(self, random_run):
        # 境界 9 是超凡终局，允许触顶；普通与中低境界不应被上限锁死
        idx = [i for i, r in enumerate(random_run["realm"]) if r < 9]
        out = []
        for a in ATTRS:
            top = sum(1 for i in idx if random_run["ratio"][a][i] >= 0.98)
            if top > max(1, len(idx) / 3.0):
                out.append((a, top))
        assert not out, "顶格局数过多（上限被频繁撞满）: %s" % out

    def test_clipping_is_no_longer_dominant(self, random_run):
        """非境界 9 玩家：被上限吞掉的量不得超过该属性终身供给的 30%"""
        idx = [i for i, r in enumerate(random_run["realm"]) if r < 9]
        out = []
        for a in ATTRS:
            c = sum(random_run["clip_lives"][i].get(a, 0) for i in idx)
            supplied = sum(abs(random_run["supply_lives"][i].get(a, 0)) for i in idx)
            s = max(1.0, supplied + c)
            if c / s > 0.30:
                out.append((a, round(c / s, 2)))
        assert not out, "上限仍在吞掉大部分收益: %s" % out


class TestChoiceMatters:
    """专注堆某一属性必须明显强于随机选择（否则玩家选什么都一样）"""

    @pytest.mark.parametrize("attr", ["智力", "体力", "魅力"])
    def test_greedy_beats_random(self, attr, random_run):
        finals = []
        for seed in range(5):
            e, _, _ = play_life(seed, greedy=attr, lives_tag="g")
            finals.append(e.player.get(attr, 0))
        greedy_mean = statistics.mean(finals)
        random_mean = statistics.mean(random_run["final"][attr])
        assert greedy_mean >= random_mean * 1.12, (
            "%s 专注玩法没有明显优势: 专注%.1f vs 随机%.1f" % (attr, greedy_mean, random_mean))


class TestDerivedAndCareer:
    """派生属性归一化 + 职业需求重标定后的可玩性"""

    def test_derived_scale_is_bounded(self):
        maxed = {a: ATTR_NATURAL_CAPS[a] for a in ATTRS}
        maxed.update({"学历": 6, "职业声望": 100})
        d = calc_derived_stats(maxed)
        for k, v in d.items():
            assert 0 <= v <= DERIVED_SCALE, "%s=%s 超出 %d" % (k, v, DERIVED_SCALE)

    def test_typical_player_can_enter_some_route(self):
        typical = {"智力": 110, "意志力": 95, "魅力": 90, "体力": 95, "健康": 80,
                   "快乐": 130, "运气": 55, "人脉": 90, "财富": 60, "学历": 2,
                   "职业声望": 5, "道德": 60}
        d = calc_derived_stats(typical)
        ok = [n for n, p in CAREER_PATHS.items()
              if d[p["main_derived"]] >= p["levels"][0]["main_need"]
              and d.get(p["sub_attr"], typical.get(p["sub_attr"], 0)) >= p["levels"][0]["sub_need"]]
        assert len(ok) >= 3, "22 岁毕业生可入职路线过少: %s / %s" % (ok, d)

    def test_max_level_is_not_trivial(self, random_run):
        maxed = sum(1 for lv in random_run["levels"] if lv >= 6)
        assert maxed <= LIVES * 0.5, "满级率过高: %d/%d" % (maxed, LIVES)

    def test_no_infinite_wealth_from_salary(self):
        """工资不再以"现有财富"为基数，杜绝指数增长"""
        from career_data import pay_salary
        base = {"当前职业路径": "创业", "创业等级": 6, "意志力": 200,
                "体力": 180, "健康": 90, "智力": 200, "魅力": 150, "人脉": 150,
                "快乐": 200, "运气": 60, "道德": 80, "学历": 5, "职业声望": 80}
        low, high = dict(base, 财富=1400), dict(base, 财富=50000)
        pay_salary(low)
        pay_salary(high)
        assert low["财富"] - 1400 == high["财富"] - 50000, "工资仍随现有财富增长"
        annual = low["财富"] - 1400
        assert 3 <= annual <= 120, "单年工资异常: %s" % annual
        pay_salary(low)
        assert low["财富"] - 1400 == annual * 2, "工资增长不是线性的"


class TestAgingBaseline:
    """衰老机制：不再随时间白送属性，只在明显偏低时回归基线"""

    def test_aging_does_not_gift_health(self):
        p = {"年龄": 30, "体力": 150, "智力": 150, "魅力": 150, "快乐": 150,
             "健康": 90, "意志力": 150, "运气": 60, "人脉": 100, "财富": 300,
             "道德": 60, "疾病": []}
        before = p["健康"]
        apply_aging(p, 1)
        assert p["健康"] <= before, "健康被凭空增加: %s -> %s" % (before, p["健康"])

    def test_low_health_recovers_to_baseline(self):
        p = {"年龄": 30, "体力": 50, "智力": 150, "魅力": 150, "快乐": 150,
             "健康": 20, "意志力": 150, "运气": 60, "人脉": 100, "财富": 300,
             "道德": 60, "疾病": []}
        apply_aging(p, 1)
        assert p["健康"] <= 60, "健康回归越过了基线: %s" % p["健康"]
        assert p["健康"] >= 20
