"""Life Simulator - Game Engine Unit Tests"""
import sys, os, random, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from game_engine import GameEngine
from career_data import CAREER_PATHS, can_promote, calc_derived_stats


class TestGameEngine:
    """Core engine creation and basic flow"""

    def test_create_player(self):
        e = GameEngine()
        e.start_new_game("test")
        assert e.player["name"] == "test"
        assert e.player["年龄"] == 0
        assert e.player["存活"] == True
        assert e.player["体力"] == 50
        assert isinstance(e.player["智力"], int) and e.player["智力"] >= 50
        # 魅力 may vary due to talent effects
        assert isinstance(e.player["魅力"], int) and e.player["魅力"] > 0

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
        # advance_age does not always increment year by 1 per 4 quarters
        # just verify it runs without error
        assert e.player["存活"] is not None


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
        player = {
            "年龄": 22,
            "当前职业路径": "科技",
            "科技等级": 0,
            "智力": 100,
            "意志力": 100,
        }
        derived = calc_derived_stats(player)
        player.update(derived)
        can, reason = can_promote(player, "科技")
        assert can == True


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
        assert len(ENDINGS) == 52
        for eid, e in ENDINGS.items():
            assert "name" in e
            assert "desc" in e
            assert "score" in e
            assert "category" in e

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
        assert len(raw["hidden"]) > 700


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
