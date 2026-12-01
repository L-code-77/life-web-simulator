# -*- coding: utf-8 -*-
"""路线连续性回归：考研、兼职转正、交融结算、开局事件链。"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from game_engine import GameEngine
from career_data import CAREER_PATHS
from data.endings import determine_ending
from game_engine_base import apply_aging, create_player


def _first_enabled(event):
    for i, choice in enumerate(event.get("choices", [])):
        if not choice.get("disabled"):
            return i
    return 0


def _play_to_graduation(engine, pick_text):
    """推进到 23 岁，并在 22 岁毕业事件中选择指定路线。"""
    turns = 0
    picked = False
    while engine.player.get("存活", True) and engine.player.get("年龄", 0) < 23 and turns < 240:
        event = engine.get_event()
        if event and event.get("choices"):
            idx = None
            for i, choice in enumerate(event["choices"]):
                if pick_text in choice.get("text", "") and not choice.get("disabled"):
                    idx = i
                    picked = True
                    break
            engine.make_choice(_first_enabled(event) if idx is None else idx)
        engine.advance_age(1)
        turns += 1
    return picked


class TestOpeningContinuity:
    def test_single_birth_then_hundred_days(self):
        for seed in range(3):
            random.seed(seed)
            engine = GameEngine()
            engine.start_new_game("opening%d" % seed)
            first = engine.get_event()
            assert first["id"].startswith("birth_"), first
            engine.make_choice(0)
            engine.advance_age(1)
            second = engine.get_event()
            assert second["id"] == "baby_fullmoon", second
            assert second["title"] == "百天纪念"
            assert "baby_birth" in engine.player.get("completed_events", [])

    def test_baby_milestones_are_ordered(self):
        path = os.path.join(os.path.dirname(__file__), "..", "backend", "events_data.json")
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        events = {e["id"]: e for e in data["childhood"] if e.get("id", "").startswith("baby_")}
        assert events["baby_roll"]["prerequisites"] == ["baby_lift"]
        assert events["baby_sit"]["prerequisites"] == ["baby_roll"]
        assert events["baby_crawl"]["prerequisites"] == ["baby_sit"]
        assert events["baby_walk"]["prerequisites"] == ["baby_crawl"]
        assert events["baby_talk"]["prerequisites"] == ["baby_sit"]


class TestRouteContinuity:
    def test_kaoyan_reaches_career_choice(self):
        random.seed(0)
        engine = GameEngine()
        engine.start_new_game("kaoyan")
        assert _play_to_graduation(engine, "考研")
        assert engine.player.get("待选择职业") is True

        event = None
        for _ in range(16):
            event = engine.get_event()
            if event and event.get("id") == "post_exam_career":
                break
            if event and event.get("choices"):
                engine.make_choice(_first_enabled(event))
            engine.advance_age(1)

        assert event is not None and event.get("id") == "post_exam_career"
        idx = next(i for i, c in enumerate(event["choices"]) if "科技" in c["text"])
        engine.make_choice(idx)
        assert engine.player.get("当前职业路径") == "科技"
        assert engine.player.get("考研完成") is True
        assert engine.player.get("考研中") is False

    def test_parttime_can_transfer_to_career(self):
        random.seed(2)
        engine = GameEngine()
        engine.start_new_game("parttime")
        assert _play_to_graduation(engine, "先做兼职")
        assert engine.player.get("兼职中") is True

        engine.advance_age(4)
        assert engine.player.get("兼职转正机会") is True

        event = None
        for _ in range(200):
            event = engine.get_event()
            if event and event.get("id") == "parttime_work" and any(
                    "转正" in c.get("text", "") for c in event["choices"]):
                break
            if event and event.get("choices"):
                engine.make_choice(_first_enabled(event))
            engine.advance_age(1)

        assert event is not None
        idx = next(i for i, c in enumerate(event["choices"]) if "转正" in c["text"])
        engine.make_choice(idx)
        assert engine.player.get("当前职业路径") in CAREER_PATHS
        assert engine.player.get("兼职中") is False
        assert engine.player.get("兼职转正机会") is False


class TestFusionEnding:
    BASE = {
        "年龄": 60, "体力": 100, "智力": 120, "魅力": 100, "财富": 200,
        "快乐": 80, "健康": 80, "道德": 60, "意志力": 100, "人脉": 80,
        "运气": 50, "当前职业路径": "科技", "科技等级": 6, "最高职业等级": 6,
        "main_system": "cultivation", "hidden_systems": {"cultivation": {"realm": 9}},
    }

    def test_chosen_and_pending_fusion_endings(self):
        chosen = determine_ending(dict(self.BASE, fusion_ending_chosen="fusion_tech_immortal"))
        assert chosen["id"] == "fusion_tech_immortal"
        assert chosen["category"] == "fusion"
        pending = determine_ending(dict(self.BASE, pending_fusion_ending="fusion_tech_immortal"))
        assert pending["id"] == "fusion_tech_immortal"

    def test_declined_fusion_falls_back(self):
        ending = determine_ending(dict(
            self.BASE,
            pending_fusion_ending="fusion_tech_immortal",
            fusion_ending_declined=True,
        ))
        assert ending["id"] != "fusion_tech_immortal"

    def test_accept_and_reject_set_different_flags(self):
        def run(choice_idx):
            random.seed(1)
            engine = GameEngine()
            engine.start_new_game("fusion")
            engine.player["fusion_ending_available"] = True
            engine.player["pending_fusion_ending"] = "fusion_tech_immortal"
            engine._current_event = {
                "id": "fusion_tech_immortal", "title": "科技修仙者", "desc": "交融",
                "choices": [
                    {"text": "接受这份命运，走向终点", "effects": {"快乐": 10}},
                    {"text": "拒绝终点，继续沉淀",
                     "effects": {"快乐": 3, "fusion_ending_available": False}},
                ],
            }
            engine.make_choice(choice_idx)
            return engine.player

        accepted = run(0)
        assert accepted.get("fusion_ending_chosen") == "fusion_tech_immortal"
        assert accepted.get("fusion_ending_declined") is False

        declined = run(1)
        assert declined.get("fusion_ending_chosen") is None
        assert declined.get("fusion_ending_declined") is True
        assert declined.get("pending_fusion_ending") is None
        assert declined.get("fusion_ending_available") is False


class TestEventContinuity:
    """生成事件不能提前消费状态；刷新/重试后必须仍能看到同一事件。"""

    def test_birth_event_survives_refresh(self):
        engine = GameEngine()
        engine.start_new_game("birth")
        first = engine.get_event()
        second = engine.get_event()
        assert first["id"].startswith("birth_")
        assert second["id"] == first["id"]
        engine.make_choice(_first_enabled(first))
        assert engine.player["出生事件已触发"] is True
        assert "baby_birth" in engine.player["completed_events"]

    def test_stage_event_survives_refresh(self):
        engine = GameEngine()
        engine.start_new_game("stage")
        engine.player.update({"年龄": 22, "季度": 1, "已触发阶段事件": []})
        first = engine.get_event()
        second = engine.get_event()
        assert first["id"] == second["id"] == "stage_22"
        engine.make_choice(_first_enabled(first))
        assert 22 in engine.player["已触发阶段事件"]

    def test_chain_event_survives_refresh(self):
        from data.events import CHAIN_EVENTS
        chain_id = CHAIN_EVENTS[0]["id"]
        engine = GameEngine()
        engine.start_new_game("chain")
        engine.player.update({"年龄": 25, "季度": 1,
                              "pending_chains": [{"next_event": chain_id, "due_age": 25, "flag": ""}]})
        first = engine.get_event()
        second = engine.get_event()
        assert first["id"] == second["id"] == chain_id
        engine.make_choice(_first_enabled(first))
        assert all(c.get("next_event") != chain_id for c in engine.player["pending_chains"])

    def test_ascension_event_survives_refresh_and_ends_run(self):
        engine = GameEngine()
        engine.start_new_game("asc")
        engine.player.update({
            "年龄": 50, "季度": 1, "main_system": "cultivation",
            "hidden_systems": {"cultivation": {"realm": 9, "progress": 0}},
        })
        engine.player.pop("ascension_chosen", None)
        first = engine.get_event()
        second = engine.get_event()
        assert first["id"] == second["id"] == "ascension_cultivation"
        engine.make_choice(0)
        assert engine.player["存活"] is False
        assert engine.player["ascension_chosen"] == "feisheng"

    def test_fusion_event_is_reachable_before_ascension(self):
        engine = GameEngine()
        engine.start_new_game("fusion")
        engine.player.update({
            "年龄": 50, "季度": 1, "当前职业路径": "科技", "科技等级": 6,
            "最高职业等级": 6, "main_system": "cultivation",
            "hidden_systems": {"cultivation": {"realm": 9, "progress": 0}},
        })
        fusion = engine.get_event()
        assert fusion["id"] == "fusion_tech_immortal"
        engine.make_choice(1)  # 拒绝交融，继续游戏
        assert engine.player["存活"] is True
        assert engine.player["fusion_ending_declined"] is True
        ascension = engine.get_event()
        assert ascension["id"] == "ascension_cultivation"

    def test_achievements_are_settled_during_play(self):
        engine = GameEngine()
        engine.start_new_game("ach")
        engine.player["年龄"] = 30
        engine.advance_turn(1, apply_titles=True)
        assert "age_30" in engine.player["已解锁成就"]

    def test_healthy_child_does_not_die_randomly(self):
        deaths = 0
        for seed in range(300):
            random.seed(seed)
            player = create_player("healthy")
            player.update({"年龄": 5, "健康": 83, "体力": 79})
            apply_aging(player, 1)
            if not player.get("存活", True):
                deaths += 1
        assert deaths == 0
