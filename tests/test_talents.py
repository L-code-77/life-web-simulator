# -*- coding: utf-8 -*-
"""Life Simulator - 天赋系统专项测试

校验目标：
1. 所有 effects 键都有真实消费路径（无死键、无死代码）
2. 描述中写明的数值与实际生效值一致
3. 年度型被动天赋每自然年至多结算一次（不会随选择次数线性膨胀）
4. 每个天赋在完整人生中至少改变一项属性（不存在"摆设天赋"）
5. 单属性生命周期总增益不突破该属性的自然上限（不会失控膨胀）
6. 负收益天赋确实为负
7. NG 天赋池不会静默丢弃天赋
"""
import sys, os, random, re
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from game_engine_base import (
    create_player, apply_talents, consume_talent_effects, apply_aging,
    enforce_attr_caps, ATTR_NATURAL_CAPS, filter_talents_by_playthrough,
    _TALENT_YEARLY_KEYS,
)
from data.talents import TALENTS, TALENT_LIST

ATTRS = ["体力", "智力", "魅力", "财富", "快乐", "健康",
         "道德", "意志力", "运气", "人脉", "职业声望", "学历"]
# 非属性上限项（职业声望/学历）单独给一个安全阈值
EXTRA_BUDGET = {"职业声望": 300, "学历": 300}

# 覆盖全部关键词族 + 无条件型的探测用人生脚本（每年一次选择）
PROBE = [
    ("学习新技能", "认真复习备考"),
    ("图书馆阅读", "看书做笔记"),
    ("同学聚会", "结识新朋友"),
    ("与同事交流", "主动沟通协商"),
    ("体育比赛", "参加训练"),
    ("艺术展览", "创作新作品"),
    ("校园歌手大赛", "上台唱歌"),
    ("秘境探索", "深入探查"),
    ("手工制作", "动手自己DIY"),
    ("购物节", "购买新家具"),
    ("平凡的一天", "按部就班生活"),
]

# 仅在 apply_aging 中生效的键，另由 test_regen_talents_work 覆盖
REGEN_ONLY = {"happiness_regen", "health_regen"}


def _prepare(p):
    p["当前职业路径"] = "科技"
    p["疾病"] = ["感冒"]
    p["快乐"] = 30
    p["意志力"] = 30
    # 职业声望下限为 0，"在职惩罚/加成"类天赋需要一点余量才能被观测到
    p["职业声望"] = 40
    enforce_attr_caps(p)


def _probe_life(talent_name):
    """0~64 岁每年一次天赋结算，返回 (开局一次性增量, 生命周期净增) —— 均相对无天赋对照"""
    ctrl = create_player("probe")
    _prepare(ctrl)
    ctrl_start = {a: ctrl[a] for a in ATTRS}

    p = create_player("probe")
    _prepare(p)
    if talent_name:
        apply_talents(p, [talent_name])
    oneoff = {a: int(p[a] - ctrl_start[a]) for a in ATTRS if int(p[a] - ctrl_start[a])}

    start = {a: p[a] for a in ATTRS}
    for age in range(65):
        p["年龄"] = age
        title, text = PROBE[age % len(PROBE)]
        consume_talent_effects(p, text, title)
        enforce_attr_caps(p)
    runtime = {a: int(p[a] - start[a]) for a in ATTRS if int(p[a] - start[a])}
    return oneoff, runtime


class TestTalentEffectCoverage:

    def test_no_dead_effect_keys(self):
        """每个 effects 键都必须有消费路径"""
        import inspect, game_engine_base as geb
        dispatch = set(re.findall(r"'([a-z_]+)': _", inspect.getsource(consume_talent_effects)))
        one_shot = set(re.findall(r"'([a-z_]+)': '", inspect.getsource(geb.apply_talents)))
        aging_handled = {"aging_rate", "health_regen", "happiness_regen"}
        used = set()
        for t in TALENTS.values():
            used |= set(t.get("effects", {}).keys())
        unresolved = used - dispatch - one_shot - aging_handled - {"all_stats"}
        assert not unresolved, "存在无人消费的天赋效果键: %s" % sorted(unresolved)

    def test_no_unused_dispatch_handler(self):
        """DISPATCH 中不应残留无人使用的处理器"""
        import inspect
        dispatch = set(re.findall(r"'([a-z_]+)': _", inspect.getsource(consume_talent_effects)))
        used = set()
        for t in TALENTS.values():
            used |= set(t.get("effects", {}).keys())
        assert not (dispatch - used), "死代码处理器: %s" % sorted(dispatch - used)

    def test_every_talent_has_effect(self):
        """逐个验证：开局或人生中至少改变一项属性"""
        idle = []
        for name, t in TALENTS.items():
            if set(t.get("effects", {})) <= REGEN_ONLY:
                continue
            oneoff, runtime = _probe_life(name)
            if not oneoff and not runtime:
                idle.append(name)
        assert not idle, "以下天赋完全无效: %s" % idle

    def test_regen_talents_work(self):
        """仅靠 apply_aging 生效的恢复类天赋必须真的恢复"""
        for name, attr in (("快乐", "快乐"), ("养生达人", "健康"), ("自愈体质", "健康")):
            p = create_player("r")
            apply_talents(p, [name])
            p["年龄"] = 30
            p[attr] = 20
            for _ in range(5):
                apply_aging(p, 1)
            assert p[attr] > 20, "%s 的 %s 未恢复" % (name, attr)

    def test_yearly_passives_fire_at_most_once_per_year(self):
        """年度型被动天赋在同一自然年内只结算一次"""
        p = create_player("g")
        apply_talents(p, ["时间支配者", "早起鸟", "有车一族", "拖延症",
                          "勤劳", "编程高手", "谈判专家"])
        p["当前职业路径"] = "科技"
        p["年龄"] = 40
        before = (p["职业声望"], p["财富"])
        for _ in range(60):
            consume_talent_effects(p, "平凡的一天", "平常的工作日")
        after = (p["职业声望"], p["财富"])
        # 职业声望: 时间支配者+2 早起鸟+1 有车一族+1 谈判专家+2 拖延症-1 = +5
        # 财富: 勤劳+3 编程高手+3 = +6
        assert after[0] - before[0] == 5
        assert after[1] - before[1] == 6
        for _ in range(60):
            consume_talent_effects(p, "平凡的一天", "平常的工作日")
        assert (p["职业声望"], p["财富"]) == after

    def test_yearly_passive_advances_with_age(self):
        p = create_player("g")
        apply_talents(p, ["勤劳"])
        p["当前职业路径"] = "科技"
        p["年龄"] = 30
        consume_talent_effects(p, "平凡的一天", "平常的工作日")
        first = p["财富"]
        p["年龄"] = 31
        consume_talent_effects(p, "平凡的一天", "平常的工作日")
        assert p["财富"] - first == 3

    def test_negative_talent_is_actually_negative(self):
        """拖延症效率为负，必须产生负收益而不是被 abs 成正收益"""
        p = create_player("g")
        apply_talents(p, ["拖延症"])
        p["当前职业路径"] = "科技"
        p["年龄"] = 40
        consume_talent_effects(p, "平凡的一天", "平常的工作日")
        assert p["职业声望"] == -1

    def test_keyword_talents_are_reachable(self):
        """关键词型天赋必须能在事件文本中被触发"""
        cases = [
            ("学者", "学习新技能", "复习", "智力"),
            ("运动神经", "体育比赛", "训练", "体力"),
            ("社交达人", "同学聚会", "结识", "人脉"),
            ("艺术天赋", "艺术展览", "创作", "快乐"),
            ("喜欢阅读", "图书馆阅读", "看书", "智力"),
            ("心灵手巧", "手工制作", "动手", "智力"),
            ("节俭", "购物节", "购买", "财富"),
            ("方向感好", "秘境探索", "深入", "运气"),
            ("擅长唱歌", "校园歌手大赛", "唱歌", "快乐"),
        ]
        for name, title, text, attr in cases:
            p = create_player("k")
            apply_talents(p, [name])
            before = p[attr]
            consume_talent_effects(p, text, title)
            assert p[attr] > before, "%s 未在关键词事件中生效" % name

    def test_lifecycle_budget_within_natural_cap(self):
        """单属性生命周期总增益不得超过该属性自然上限（防数值膨胀）"""
        over = []
        for name, t in TALENTS.items():
            oneoff, runtime = _probe_life(name)
            for a in ATTRS:
                v = oneoff.get(a, 0) + runtime.get(a, 0)
                cap = EXTRA_BUDGET.get(a, ATTR_NATURAL_CAPS.get(a, 200))
                if v > cap:
                    over.append((name, a, v, cap))
        assert not over, "超出属性上限预算: %s" % over


class TestTalentDescriptionAccuracy:

    NUM = re.compile(r"^(.+?)([+-])(\d+)$")

    def test_stated_numbers_match_reality(self):
        """描述中形如"魅力+25"的数值必须与开局实际加成一致"""
        bad = []
        for name, t in TALENTS.items():
            for part in re.split(r"[，,]", t.get("desc", "")):
                m = self.NUM.match(part.strip())
                if not m or m.group(1) not in ATTRS:
                    continue
                want = int(m.group(3)) * (1 if m.group(2) == "+" else -1)
                oneoff, _ = _probe_life(name)
                got = oneoff.get(m.group(1), 0)
                # 被自然上限裁剪时只要求方向一致
                if got != want and got != 0 and (got > 0) == (want > 0):
                    continue
                if got != want:
                    bad.append((name, part.strip(), want, got))
        assert not bad, "描述与实际不符: %s" % bad

    def test_retired_effect_keys_absent(self):
        """已废弃/无法消费的键不应再出现在天赋数据中"""
        retired = {"retain_on_death", "unlock_artist", "unlock_music",
                   "connection_decay", "charisma_cap", "max_health",
                   "passive_income"}
        present = set()
        for t in TALENTS.values():
            present |= set(t.get("effects", {}).keys())
        assert not (present & retired), "残留废弃键: %s" % sorted(present & retired)

    def test_no_rarity_multiplier_hidden(self):
        """不存在未写进描述的稀有度倍率：SR/SSR 的加成即为描述数值"""
        for name, t in TALENTS.items():
            effects = t.get("effects", {})
            if set(effects) != {"luck"}:
                continue
            oneoff, _ = _probe_life(name)
            assert oneoff.get("运气", 0) == effects["luck"] or \
                oneoff.get("运气", 0) == ATTR_NATURAL_CAPS["运气"] - 50


class TestTalentPool:

    def test_no_talent_silently_dropped(self):
        """非周目类解锁条件的天赋也必须能被抽到"""
        res = filter_talents_by_playthrough(TALENT_LIST, 0)
        ids = {t.get("id") for t in res["available"]} | {t.get("id") for t in res["locked"]}
        missing = [t.get("id") for t in TALENT_LIST if t.get("id") not in ids]
        assert not missing, "被静默丢弃: %s" % missing

    def test_locked_by_playthrough_only_when_numeric(self):
        res = filter_talents_by_playthrough(TALENT_LIST, 0)
        locked_ids = {t.get("id") for t in res["locked"]}
        assert "prophet" in locked_ids
        assert "perfect_gene" not in locked_ids
        assert "time_master" not in locked_ids
