"""存档兼容层测试：旧档补齐、结构归一化与接口往返。"""
import os
import sys
import uuid
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import app
from models import get_db
from save_migration import SAVE_VERSION, migrate_save


def test_legacy_save_gets_defaults():
    player, meta = migrate_save({
        "name": "旧存档",
        "年龄": 22,
        "季度": 5,
        "main_system": "not_a_system",
    })
    assert player["name"] == "旧存档"
    assert player["季度"] == 1
    assert player["年龄"] == 22
    assert player["main_system"] is None
    assert isinstance(player["_event_cooldown"], dict)
    assert isinstance(player["hidden_systems"], dict)
    assert isinstance(player["天赋"], list)
    assert meta["save_version"] == SAVE_VERSION
    assert meta["migrated"] is True


def test_system_state_is_clamped():
    player, meta = migrate_save({
        "save_version": SAVE_VERSION,
        "player": {
            "name": "体系存档",
            "hidden_systems": {"cultivation": {"realm": 12, "progress": -8}},
            "main_system": "cultivation",
        },
    })
    data = player["hidden_systems"]["cultivation"]
    assert data["realm"] == 9
    assert data["progress"] == 0
    assert data["ring"] == 0
    assert data["flags"] == {}
    assert player["main_system"] == "cultivation"
    assert meta["migrated"] is True


def test_cooldown_values_are_cleaned():
    player, _ = migrate_save({
        "save_version": SAVE_VERSION,
        "player": {
            "name": "冷却存档",
            "_event_cooldown": {"event_a": "12", "event_b": -1,
                                "event_c": "bad", 3: 5},
        },
    })
    assert player["_event_cooldown"] == {"event_a": 12}


def test_save_load_roundtrip():
    with app.test_client() as client:
        username = "pytest_save_" + uuid.uuid4().hex[:8]
        client.post("/api/auth/register",
                    json={"username": username, "password": "pytest_pass"})
        login = client.post("/api/auth/login",
                            json={"username": username, "password": "pytest_pass"})
        assert login.status_code == 200, login.get_json()
        headers = {"Authorization": "Bearer " + login.get_json()["token"]}

        start = client.post("/api/game/start", json={"name": "存档往返"})
        player = start.get_json()["player"]
        saved = client.post("/api/game/save", json={"slot": 1, "player": player},
                            headers=headers)
        assert saved.status_code == 200, saved.get_json()

        loaded = client.post("/api/game/load", json={"slot": 1}, headers=headers)
        assert loaded.status_code == 200, loaded.get_json()
        body = loaded.get_json()
        assert body["player"]["name"] == "存档往返"
        assert body["player"]["季度"] in (1, 2, 3, 4)
        assert body["save_version"] == SAVE_VERSION
        assert body["content_version"] >= 1

        listing = client.get("/api/game/saves", headers=headers)
        assert listing.status_code == 200
        assert listing.get_json()["saves"][0]["save_version"] == SAVE_VERSION


def test_legacy_save_is_persisted_after_load():
    with app.test_client() as client:
        username = "pytest_legacy_" + uuid.uuid4().hex[:8]
        client.post("/api/auth/register",
                    json={"username": username, "password": "pytest_pass"})
        login = client.post("/api/auth/login",
                            json={"username": username, "password": "pytest_pass"})
        headers = {"Authorization": "Bearer " + login.get_json()["token"]}

        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()["id"]
        legacy = {"player": {"name": "老档", "年龄": 10, "季度": 5}}
        db.execute("INSERT INTO saves (user_id, slot, player_data, age, turn) VALUES (?,?,?,?,?)",
                   (uid, 2, json.dumps(legacy), 10, 0))
        db.commit()
        db.close()

        first = client.post("/api/game/load", json={"slot": 2}, headers=headers)
        assert first.status_code == 200, first.get_json()
        first_body = first.get_json()
        assert first_body["migrated"] is True
        assert first_body["player"]["季度"] == 1

        second = client.post("/api/game/load", json={"slot": 2}, headers=headers)
        second_body = second.get_json()
        assert second_body["migrated"] is False
        assert second_body["player"]["冒险_保守"] == first_body["player"]["冒险_保守"]
