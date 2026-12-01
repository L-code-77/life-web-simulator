# -*- coding: utf-8 -*-
"""可达性回归：家庭线、学历成就、统计字段、称号门槛与接口契约。"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from game_engine import GameEngine
from data.events import get_event_by_id, check_event_requirements
from data.achievements import check_achievements
from data.titles import TITLES, check_titles
from data.summary import generate_life_summary


def _engine(age=0, **attrs):
    e = GameEngine()
    e.start_new_game("test")
    e.player["年龄"] = age
    e.player.update(attrs)
    return e


class TestEducationAchievements:
    def test_phd_achievement_reads_education_key(self):
        assert "graduate_phd" in check_achievements({"学历": 4}, [])

    def test_eternal_student_is_reachable(self):
        from data.endings import ENDINGS
        cond = ENDINGS["eternal_student"].get("condition")
        if cond is None:
            pytest.skip("结局使用分数判定")
        assert cond({"学历": 5, "年龄": 40}) is True


class TestFamilyChain:
    def test_wedding_sets_spouse_flags(self):
        e = _engine(age=25)
        e._current_event = get_event_by_id("M101")
        result = e.make_choice(0)
        assert "error" not in result
        assert e.player["有配偶"] is True
        assert e.player["婚姻年份"] == 0

    def test_pregnancy_requires_spouse(self):
        event = get_event_by_id("M102")
        assert not check_event_requirements(event, {"年龄": 26, "有配偶": False})
        assert check_event_requirements(event, {"年龄": 26, "有配偶": True})
        e = _engine(age=26, 有配偶=True, 婚姻年份=1)
        e._current_event = event
        assert "error" not in e.make_choice(0)
        assert e.player["有孩子"] is True
        assert e.player["孩子数量"] >= 1

    def test_child_events_need_children(self):
        for eid in ("W30", "E107", "L07"):
            event = get_event_by_id(eid)
            assert event, eid
            assert not check_event_requirements(
                event, {"年龄": 40, "有配偶": True, "有孩子": False}), eid
        assert not check_event_requirements(
            get_event_by_id("E12"), {"年龄": 60, "有配偶": False})
        assert check_event_requirements(
            get_event_by_id("E12"), {"年龄": 60, "有配偶": True})

    def test_marriage_years_increment(self):
        e = _engine(age=30, 有配偶=True, 婚姻年份=0)
        e.advance_age(quarters=4)
        assert e.player["婚姻年份"] >= 1


class TestChoiceStats:
    def test_choice_records_and_wealth_tracking(self):
        e = _engine(age=20)
        e._current_event = {
            "id": "unit_stats", "title": "测试", "desc": "测试",
            "choices": [{"text": "捐出一笔钱", "effects": {"财富": -10, "道德": 3}}],
        }
        e.make_choice(0)
        assert e.player["累计财富波动"] >= 10
        assert e.player["财富波动"] <= -10
        assert e.player["业力总分"] == 3
        assert e.player["帮助次数"] >= 1
        assert len(e.player["选择记录"]) == 1


class TestRegressionEdgeCases:
    def test_pending_fusion_summary_is_not_an_obituary(self):
        summary = generate_life_summary({
            "name": "测试者", "年龄": 60,
            "pending_fusion_ending": "fusion_tech_immortal",
            "fusion_ending_declined": False,
        })
        assert "享年" not in summary
        assert "终极蜕变" in summary

    def test_declined_fusion_keeps_ordinary_wording(self):
        summary = generate_life_summary({
            "name": "测试者", "年龄": 60,
            "pending_fusion_ending": "fusion_tech_immortal",
            "fusion_ending_declined": True,
        })
        assert "享年" in summary

    def test_unavailable_route_gap_text_is_never_empty(self, monkeypatch):
        import game_engine_class
        monkeypatch.setattr(game_engine_class, "calc_derived_stats", lambda _p: {})
        e = _engine(age=22)
        event = e._generate_graduation_event()
        disabled = [c for c in event["choices"] if c.get("disabled")]
        assert disabled
        for choice in disabled:
            assert "条件不足：）" not in choice["text"]
            assert not choice["text"].endswith("条件不足：")

    def test_low_attribute_counter_resets_after_recovery(self):
        from game_engine_base import apply_aging
        p = {
            "年龄": 30, "存活": True, "main_system": "cultivation",
            "hidden_systems": {"cultivation": {"realm": 5}},
            "体力": 120, "健康": 120, "魅力": 100, "快乐": 100,
            "智力": 100, "意志力": 100, "运气": 50, "财富": 500,
            "道德": 50, "人脉": 50, "职业声望": 0, "疾病": [],
            "低属性季度": 3,
        }
        apply_aging(p, 1)
        assert p["低属性季度"] == 0


class TestTitles:
    def test_top_titles_are_not_free(self):
        p = {"年龄": 30, "体力": 100, "智力": 100, "魅力": 100, "财富": 200,
             "快乐": 100, "健康": 100, "道德": 60, "意志力": 100, "人脉": 100,
             "运气": 50, "学历": 2, "职业声望": 20, "已获得称号": [],
             "业力总分": 0, "选择次数": 10, "选择记录": []}
        earned = check_titles(p)
        for tid in ("genius_t", "beauty_t", "hunk_t", "ceo_t", "happy_god_t"):
            assert tid not in earned, tid

    def test_title_meta_complete(self):
        for tid, data in TITLES.items():
            assert data.get("name"), tid
            assert data.get("icon"), tid


class TestAPI:
    @pytest.fixture
    def client(self):
        from app import app
        with app.test_client() as c:
            yield c

    def test_titles_endpoint(self, client):
        r = client.get("/api/titles")
        assert r.status_code == 200
        assert len(r.get_json()["titles"]) > 10

    def test_hidden_achievement_is_masked(self, client):
        r = client.get("/api/achievements")
        assert r.status_code == 200
        hidden = [a for a in r.get_json()["achievements"] if a["id"] == "miracle"]
        assert hidden and hidden[0]["name"] == "隐藏成就"
        assert hidden[0]["desc"] == "完成特殊条件后解锁"

    def test_leaderboard_rejects_tampered_score(self, client):
        from app import app as _app
        username = "score_guard_%s" % os.getpid()
        client.post("/api/auth/register", json={"username": username, "password": "pw123456"})
        token = client.post("/api/auth/login",
                            json={"username": username, "password": "pw123456"}).get_json()["token"]
        start = client.post("/api/game/start", json={"name": "t"}).get_json()
        r = client.post("/api/leaderboard/submit",
                        headers={"Authorization": "Bearer " + token},
                        json={"score": 99999, "age": 30, "ending": "x", "summary": "",
                              "player": start["player"], "ending_id": "ordinary"})
        assert r.status_code == 400
        assert "分数" in r.get_json()["error"]


class TestSystemResources:
    def test_every_system_initialises_its_resource_key(self):
        from data.systems import SYSTEM_DEFINITIONS, update_system_resources
        for sid, definition in SYSTEM_DEFINITIONS.items():
            player = {"main_system": sid, "hidden_systems": {},
                      definition["main_attr"]: 80,
                      definition["secondary_attr"]: 60}
            update_system_resources(player)
            assert definition["resource_key"] in player, sid
            assert player[definition["resource_key"]] > 0, sid

    def test_existing_resource_is_not_overwritten(self):
        from data.systems import update_system_resources
        player = {"main_system": "cultivation", "hidden_systems": {},
                  "智力": 100, "意志力": 100, "灵力值": 42}
        update_system_resources(player)
        assert player["灵力值"] == 42


class TestEndingRouting:
    def _career_player(self, path):
        from game_engine_base import create_player
        p = create_player("c")
        for attr in ("体力", "智力", "魅力", "意志力", "人脉", "健康", "快乐", "道德"):
            p[attr] = 200
        p.update({"年龄": 60, "当前职业路径": path, path + "等级": 6,
                  "最高职业等级": 6, "财富": 1500, "职业声望": 120})
        return p

    def test_career_endings_match_active_path(self):
        from data.endings import ENDINGS
        expected = {"科技": "tech", "商业": "business", "创意": "creative",
                    "公务员": "government", "体育": "sports", "创业": "business"}
        for path, category in expected.items():
            player = self._career_player(path)
            hits = [e for e in ENDINGS.values()
                    if e.get("tier") == "career" and e["condition"](player)]
            assert hits, path
            assert all(h.get("category") == category for h in hits), (
                path, [h["id"] for h in hits])

    def test_nine_ascension_routes_reach_their_ending(self):
        from data.endings import determine_ending
        expected = {
            "cultivation": "feisheng", "vampire": "vampire_lord",
            "beast": "beast_king", "mech": "mech_god", "spirit": "spirit_judge",
            "art": "art_legend", "magic": "magic_god",
            "psychic": "psychic_overlord", "faith": "god_king",
        }
        for sid, ending_id in expected.items():
            e = _engine(age=60)
            e.player["main_system"] = sid
            e.player.setdefault("hidden_systems", {})[sid] = {"realm": 9, "progress": 0}
            for attr in ("体力", "健康", "智力", "魅力", "意志力", "快乐", "道德"):
                e.player[attr] = max(e.player.get(attr, 50), 120)
            event = e.get_event()
            assert event and event["id"] == "ascension_" + sid, sid
            e.make_choice(0)
            assert e.player.get("存活") is False, sid
            assert determine_ending(e.player).get("id") == ending_id, sid


class TestLifeStateConsistency:
    def test_dead_player_is_not_revived_by_realm_bonus(self):
        from game_engine_base import apply_aging
        from game_engine_base import create_player
        p = create_player("dead")
        p.update({"年龄": 95, "健康": 0, "体力": 0, "存活": False,
                  "死亡原因": "衰老死亡", "main_system": "cultivation",
                  "hidden_systems": {"cultivation": {"realm": 5, "progress": 0}},
                  "寿命加成": 0, "疾病": []})
        apply_aging(p, 1)
        assert p["存活"] is False

    def test_titles_do_not_buff_corpse(self):
        from data.titles import check_titles
        p = {"存活": False, "年龄": 80, "快乐": 0, "健康": 0, "体力": 0,
             "已获得称号": [], "选择记录": []}
        check_titles(p)
        assert p.get("健康", 0) == 0 and p.get("体力", 0) == 0
