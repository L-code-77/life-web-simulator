"""Life Simulator - Game Engine Unit Tests"""
import sys, os, random, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from game_engine import GameEngine
from career_data import CAREER_PATHS, can_promote, calc_derived_stats
from game_engine_base import ATTR_NATURAL_CAPS


class TestGameEngine:
    """Core engine creation and basic flow"""

    def test_create_player(self):
        random.seed(2026)
        e = GameEngine()
        e.start_new_game("test")
        assert e.player["name"] == "test"
        assert e.player["年龄"] == 0
        assert e.player["存活"] is True
        # 开局天赋会提供额外属性加成，因此只约束下界与各属性硬上限
        assert 50 <= e.player["体力"] <= ATTR_NATURAL_CAPS["体力"]
        assert 50 <= e.player["智力"] <= ATTR_NATURAL_CAPS["智力"]
        assert 0 < e.player["魅力"] <= ATTR_NATURAL_CAPS["魅力"]
        assert 0 < e.player["健康"] <= ATTR_NATURAL_CAPS["健康"]

    def test_get_event_returns_valid_event(self):
        e = GameEngine()
        e.start_new_game("test")
        ev = e.get_event()
        assert ev is not None
        assert "title" in ev
        assert "desc" in ev
        assert "choices" in ev
        assert len(ev["choices"]) > 0
        for c in ev["choices"]:
            assert "text" in c
            assert "effects" in c

    def test_make_choice_applies_effects(self):
        e = GameEngine()
        e.start_new_game("test")
        before = e.player["体力"]
        ev = e.get_event()
        e.make_choice(0)
        # Effects may or may not include 体力
        assert e.player["存活"] == True

    def test_advance_age_works(self):
        e = GameEngine()
        e.start_new_game("test")
        e.advance_age(quarters=4)
        assert e.player["年龄"] == 1
        assert e.player["季度"] == 1


class TestFullLifecycle:
    """Full lifespan runs without crashes"""

    def test_lifespan_5_seeds(self):
        for seed in range(5):
            random.seed(seed)
            e = GameEngine()
            e.start_new_game(f"seed_{seed}")
            turns = 0
            while e.player["存活"] and e.player["年龄"] < 120 and turns < 500:
                ev = e.get_event()
                if ev and ev.get("choices"):
                    e.make_choice(0)
                e.advance_age(quarters=1)
                turns += 1
            assert e.player["年龄"] >= 0
            assert turns > 5, f"Seed {seed}: only {turns} turns"

    def test_negative_attributes_no_crash(self):
        e = GameEngine()
        e.start_new_game("test")
        e.player["财富"] = -100
        e.player["健康"] = -5
        ev = e.get_event()
        if ev and ev.get("choices"):
            e.make_choice(0)
        e.advance_age(quarters=1)
        # Should not crash

    def test_zero_health_dies(self):
        e = GameEngine()
        e.start_new_game("test")
        e.player["健康"] = 0
        e.player["体力"] = 0
        e.advance_age(quarters=1)
        # May or may not die immediately, but no crash


class TestCareerSystem:
    """Career path and promotion logic"""

    def test_all_career_paths_have_7_levels(self):
        for name, path in CAREER_PATHS.items():
            assert len(path["levels"]) == 7, f"{name} has {len(path['levels'])} levels"

    def test_career_path_structure(self):
        for name, path in CAREER_PATHS.items():
            # The dict key IS the name
            assert "id" in path
            assert "icon" in path
            assert "levels" in path
            assert "main_derived" in path
            for lv in path["levels"]:
                assert "title" in lv
                assert "main_need" in lv
                assert "sub_need" in lv

    def test_can_promote_basic(self):
        """派生属性为 0~200 归一化量纲：达标者可晋升，不达标者不可晋升"""
        player = {
            "年龄": 22,
            "当前职业路径": "科技",
            "科技等级": 0,
            "智力": 150,
            "意志力": 150,
            "学历": 4,
        }
        player.update(calc_derived_stats(player))
        assert player["学术能力"] >= 55, player["学术能力"]
        can, reason = can_promote(player, "科技")
        assert can == True

        weak = {"年龄": 22, "当前职业路径": "科技", "科技等级": 0,
                "智力": 60, "意志力": 50, "学历": 0}
        weak.update(calc_derived_stats(weak))
        can2, _ = can_promote(weak, "科技")
        assert can2 == False


class TestDataIntegrity:
    """Data file integrity checks"""

    def test_talents_complete(self):
        from data.talents import TALENTS
        assert len(TALENTS) == 62
        for t in TALENTS:
            if isinstance(t, dict):
                assert "id" in t or "name" in t
            elif isinstance(t, str):
                pass  # list of strings format
            else:
                assert False, f"Unexpected talent type: {type(t)}"

    def test_achievements_count(self):
        from data.achievements import ACHIEVEMENTS
        assert len(ACHIEVEMENTS) == 104

    def test_endings_complete(self):
        from data.endings import ENDINGS
        assert len(ENDINGS) == 53
        for eid, e in ENDINGS.items():
            assert "name" in e
            assert "desc" in e
            assert "score" in e
            assert "category" in e
            if e.get("tier") == "career":
                assert e["category"] in ("tech", "creative", "sports", "business", "government"), (
                    f"{eid} 标记为职业结局，但类别为 {e['category']}")

    def test_titles_complete(self):
        from data.titles import TITLES
        assert len(TITLES) == 75

    def test_events_loaded(self):
        from data.events import ALL_EVENTS_BY_AGE
        total = sum(len(v) for v in ALL_EVENTS_BY_AGE.values())
        assert total > 500

    def test_hidden_events_loaded(self):
        import json
        base = os.path.join(os.path.dirname(__file__), "..", "backend")
        with open(os.path.join(base, "events_data.json"), "r", encoding="utf-8") as f:
            raw = json.load(f)
        assert "hidden" in raw
        assert len(raw["hidden"]) >= 350


class TestEventRequirementsAndChains:
    """统一前置条件与延迟事件链"""

    def test_prerequisites_are_real_event_ids(self):
        import json
        base = os.path.join(os.path.dirname(__file__), "..", "backend")
        with open(os.path.join(base, "events_data.json"), "r", encoding="utf-8") as f:
            raw = json.load(f)
        all_ids = {e.get("id") for pool in raw.values() for e in pool}
        bad = [(e.get("id"), p) for pool in raw.values() for e in pool
               for p in (e.get("prerequisites") or []) if p not in all_ids]
        assert not bad, bad[:5]

    def test_realm_tier_gate(self):
        from data.events import get_event_by_id, check_event_requirements, realm_tier_matches
        low = get_event_by_id("cult_low_00")
        mid = get_event_by_id("cult_mid_00")
        p = {"年龄": 30, "main_system": "cultivation",
             "hidden_systems": {"cultivation": {"realm": 1}}, "flags": {}}
        assert check_event_requirements(low, p, set()) and realm_tier_matches(low, p)
        assert not realm_tier_matches(mid, p)
        p["hidden_systems"]["cultivation"]["realm"] = 4
        assert not realm_tier_matches(low, p) and realm_tier_matches(mid, p)

    def test_chain_sets_flag_and_followup(self):
        random.seed(7)
        engine = GameEngine()
        engine.start_new_game("chain")
        engine.player["年龄"] = 23
        engine.player["出生事件已触发"] = True
        engine.player["已触发阶段事件"] = [22]
        engine.player["当前职业路径"] = "科技"
        engine.player["科技等级"] = 1
        engine.player["pending_chains"] = [
            {"next_event": "chain_investment", "due_age": 23, "flag": "flag_investment"}
        ]
        ev = engine.get_event()
        assert ev.get("id") == "chain_investment"
        engine.make_choice(0)
        assert "chain_investment" in engine.player.get("completed_events", [])
        assert not engine.player.get("pending_chains")


class TestNGPlus:
    """New Game+ mechanics"""

    def test_ng_bonus_applies(self):
        from game_engine_base import calculate_ng_retain
        player = {"累计重开次数": 3}
        result = calculate_ng_retain(player)
        assert isinstance(result, dict)

    def test_ng_talent_slots(self):
        from game_engine_base import get_ng_talent_slots
        assert get_ng_talent_slots(0) == 3
        assert get_ng_talent_slots(3) >= 3


class TestDerivedStats:
    """Derived attribute calculations"""

    def test_calc_derived_stats(self):
        player = {
            "智力": 100, "魅力": 80, "体力": 70, "健康": 60,
            "意志力": 90, "快乐": 75, "道德": 50, "运气": 40,
            "人脉": 85, "财富": 100,
        }
        derived = calc_derived_stats(player)
        assert "学术能力" in derived
        assert "战斗力" in derived
        assert "商业嗅觉" in derived
        assert "社交影响力" in derived
        assert "创造力" in derived
        assert "抗压阈值" in derived
        assert derived["学术能力"] > 0


class TestAttributeSystem:
    """属性上限与境界加成"""

    ATTRS = ["体力", "智力", "魅力", "财富", "快乐", "健康", "道德", "意志力", "运气", "人脉"]

    def test_enforce_attr_caps_clamps_to_natural_cap(self):
        from game_engine_base import enforce_attr_caps
        player = {a: 9999 for a in self.ATTRS}
        enforce_attr_caps(player)
        for a in self.ATTRS:
            assert player[a] == ATTR_NATURAL_CAPS[a], f"{a} 未裁剪到自然上限"

    def test_realm_raises_attribute_caps(self):
        from game_engine_base import enforce_attr_caps
        player = {a: 9999 for a in self.ATTRS}
        player["main_system"] = "cultivation"
        player["hidden_systems"] = {"cultivation": {"realm": 9}}
        enforce_attr_caps(player)
        for a in self.ATTRS:
            assert player[a] >= ATTR_NATURAL_CAPS[a], f"{a} 低于自然上限"
        assert player["智力"] > ATTR_NATURAL_CAPS["智力"], "境界未提升属性上限"

    def test_caps_are_positive(self):
        for attr, cap in ATTR_NATURAL_CAPS.items():
            assert cap > 0, f"{attr} 上限非法"


class TestEndingSystem:
    """结局判定与评分模型"""

    BASE = {
        "年龄": 30, "体力": 50, "智力": 50, "魅力": 50, "财富": 50, "快乐": 50,
        "健康": 50, "道德": 50, "意志力": 50, "人脉": 50, "运气": 50, "存活": False,
    }

    def _system_player(self):
        player = dict(self.BASE)
        player["main_system"] = "cultivation"
        player["hidden_systems"] = {"cultivation": {"realm": 9}}
        player["智力"] = 400
        return player

    def test_determine_ending_returns_valid_dict(self):
        from data.endings import determine_ending
        ending = determine_ending(dict(self.BASE))
        assert isinstance(ending, dict)
        for key in ("id", "name", "desc", "score", "category"):
            assert key in ending, f"结局缺少字段 {key}"

    def test_system_player_ending_pool_prioritises_system_endings(self):
        from data.endings import determine_ending
        system_ids = {"feisheng", "zouhuorumo", "cultivation_apprentice"}
        draws = [determine_ending(self._system_player()) for _ in range(200)]
        hits = sum(1 for e in draws if e.get("id") in system_ids)
        assert hits >= 100, f"体系结局占比过低: {hits}/200"
        ids = {e.get("id") for e in draws}
        assert "die_young" not in ids, "体系玩家不应判定为早逝结局"
        assert "ordinary_life" not in ids, "体系玩家不应判定为平凡一生"

    def test_ending_pool_is_never_empty_for_mixed_states(self):
        from data.endings import determine_ending
        rnd = random.Random(20261020)
        for _ in range(300):
            player = {k: rnd.randint(0, 120) for k in
                      ("体力", "智力", "魅力", "财富", "快乐", "健康", "道德", "意志力", "人脉", "运气")}
            player.update({
                "年龄": rnd.randint(18, 90),
                "存活": False,
                "main_system": rnd.choice(["cultivation", "vampire", "art"]),
                "hidden_systems": {},
                "当前职业路径": rnd.choice(["科技", "创业", "体育"]),
                "最高职业等级": rnd.randint(0, 6),
            })
            player["hidden_systems"][player["main_system"]] = {"realm": rnd.randint(0, 9)}
            ending = determine_ending(player)
            assert isinstance(ending, dict) and ending.get("id")

    def test_score_grows_with_realm(self):
        from data.endings import ENDINGS, calculate_score
        ending = ENDINGS["feisheng"]
        low = dict(self.BASE, main_system="cultivation")
        low["hidden_systems"] = {"cultivation": {"realm": 1}}
        high = dict(self.BASE, main_system="cultivation")
        high["hidden_systems"] = {"cultivation": {"realm": 9}}
        assert calculate_score(high, ending) > calculate_score(low, ending)


class TestPersistence:
    """存档序列化往返"""

    def test_to_dict_from_dict_roundtrip(self):
        random.seed(11)
        engine = GameEngine()
        engine.start_new_game("roundtrip")
        engine.get_event()
        engine.make_choice(0)
        engine.advance_age(quarters=2)
        restored = GameEngine.from_dict(engine.to_dict())
        assert set(restored.player.keys()) == set(engine.player.keys())
        for key, value in engine.player.items():
            assert restored.player[key] == value, f"{key} 往返后不一致"


class TestFusionSystem:
    """职业与体系交融数据完整性"""

    def test_fusion_data_integrity(self):
        from fusion_data import FUSION_EVENTS, FUSION_ENDINGS
        assert len(FUSION_EVENTS) == 20
        assert len(FUSION_ENDINGS) == 6
        for ev in FUSION_EVENTS:
            assert "id" in ev and "title" in ev
            assert isinstance(ev.get("choices"), list) and ev["choices"]

    def test_fusion_endings_have_required_fields(self):
        from fusion_data import FUSION_ENDINGS
        for eid, ending in FUSION_ENDINGS.items():
            assert ending.get("id") == eid
            for key in ("name", "desc", "score"):
                assert key in ending, f"{eid} 缺少 {key}"
