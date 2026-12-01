"""Life Simulator - API Integration Tests"""
import sys, os, uuid, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from app import app


@pytest.fixture
def client():
    with app.test_client() as c:
        yield c


class TestGameAPI:
    """Game-related API endpoints"""

    def test_talent_pool(self, client):
        r = client.get("/api/game/talent-pool")
        assert r.status_code == 200
        data = r.get_json()
        assert "pool" in data
        assert len(data["pool"]) > 50

    def test_start_game(self, client):
        r = client.post("/api/game/start", json={"name": "test"})
        assert r.status_code == 200
        data = r.get_json()
        assert "player" in data
        assert "current_event" in data
        assert "event_token" in data and data["event_token"]
        assert data["player"]["name"] == "test"

    def test_choose_and_advance(self, client):
        r = client.post("/api/game/start", json={"name": "test"})
        data = r.get_json()
        r = client.post("/api/game/choose", json={
            "player": data["player"], "choice_index": 0, "event_token": data["event_token"]
        })
        assert r.status_code == 200
        data2 = r.get_json()
        r = client.post("/api/game/advance", json={"player": data2["player"], "quarters": 1})
        assert r.status_code == 200

    def test_ending(self, client):
        r = client.post("/api/game/start", json={"name": "test"})
        data = r.get_json()
        r = client.post("/api/game/choose", json={
            "player": data["player"], "choice_index": 0, "event_token": data["event_token"]
        })
        data2 = r.get_json()
        r = client.post("/api/game/advance", json={"player": data2["player"], "quarters": 1})
        data3 = r.get_json()
        r = client.post("/api/game/ending", json={"player": data3["player"]})
        assert r.status_code == 200
        end_data = r.get_json()
        assert "ending" in end_data
        assert "score" in end_data

    def test_end_turn(self, client):
        r = client.post("/api/game/start", json={"name": "test"})
        data = r.get_json()
        r = client.post("/api/game/end-turn", json={"player": data["player"]})
        assert r.status_code == 200
        result = r.get_json()
        assert "player" in result
        # event may be inside a nested result field
        assert "event" in result or "result" in result

    def test_choose_rejects_unknown_event(self, client):
        r = client.post("/api/game/start", json={"name": "test"})
        data = r.get_json()
        r = client.post("/api/game/choose", json={
            "player": data["player"], "choice_index": 0,
            "event": {"id": "forged_event",
                      "choices": [{"text": "作弊", "effects": {"智力": 999}}]},
        })
        assert r.status_code == 400

    def test_malformed_player_attributes_never_crash(self, client):
        bad = {"体力": "x", "智力": None, "快乐": [], "年龄": "二十三"}
        for path in ("/api/game/advance", "/api/game/end-turn",
                     "/api/game/ending", "/api/game/summary"):
            r = client.post(path, json={"player": bad})
            assert r.status_code < 500, (path, r.status_code, r.get_data(as_text=True))

    def test_choose_rejects_invalid_choice(self, client):
        r = client.post("/api/game/start", json={"name": "test"})
        data = r.get_json()
        r = client.post("/api/game/choose", json={
            "player": data["player"], "choice_index": 99,
            "event_token": data["event_token"],
        })
        assert r.status_code == 400

    def test_turn_flow_with_tokens(self, client):
        """连续 12 个回合必须始终能拿到新的事件凭证。"""
        r = client.post("/api/game/start", json={"name": "flow"})
        data = r.get_json()
        player, token = data["player"], data["event_token"]
        for _ in range(12):
            r = client.post("/api/game/choose", json={
                "player": player, "choice_index": 0, "event_token": token})
            assert r.status_code == 200, r.get_json()
            chosen = r.get_json()
            r = client.post("/api/game/advance", json={
                "player": chosen["player"], "quarters": 1})
            assert r.status_code == 200
            step = r.get_json()
            player, token = step["player"], step["event_token"]
            assert token, "advance 必须返回事件凭证"
            if not player.get("存活"):
                break
        assert player["年龄"] >= 1

    def test_token_overrides_client_event(self, client):
        """带合法凭证时，客户端伪造的 event 必须被忽略。"""
        r = client.post("/api/game/start", json={"name": "test"})
        data = r.get_json()
        before = data["player"]["智力"]
        r = client.post("/api/game/choose", json={
            "player": data["player"], "choice_index": 0,
            "event_token": data["event_token"],
            "event": {"id": "forged",
                      "choices": [{"text": "作弊", "effects": {"智力": 9999}}]},
        })
        assert r.status_code == 200
        after = r.get_json()["player"]["智力"]
        assert after < before + 100

    def test_leaderboard(self, client):
        r = client.get("/api/leaderboard")
        assert r.status_code == 200
        data = r.get_json()
        # leaderboard may return list or dict
        assert data is not None

    def test_achievements(self, client):
        r = client.get("/api/achievements")
        assert r.status_code == 200
        data = r.get_json()
        # achievements may be list or dict
        assert data is not None


class TestAuthAPI:
    """Authentication API endpoints"""

    def test_register_login(self, client):
        # Register (may return 200 or 201)
        r = client.post("/api/auth/register", json={"username": "pytest_user2", "password": "pytest_pass2"})
        assert r.status_code in (200, 201, 400)
        # Login
        r = client.post("/api/auth/login", json={"username": "pytest_user2", "password": "pytest_pass2"})
        assert r.status_code == 200
        data = r.get_json()
        assert "token" in data or "access_token" in data

    def test_login_wrong_password(self, client):
        r = client.post("/api/auth/login", json={"username": "nobody", "password": "wrong"})
        # Should return 4xx
        assert r.status_code >= 400

    def test_leaderboard_filters_legacy_text_score(self, client):
        from models import get_db
        name = "legacy_" + uuid.uuid4().hex[:8]
        db = get_db()
        cur = db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (name, "x"))
        uid = cur.lastrowid
        db.execute("INSERT INTO leaderboard (user_id, score, age) VALUES (?, ?, ?)", (uid, "abc", 30))
        db.commit()
        db.close()
        rows = client.get("/api/leaderboard").get_json()
        assert all(isinstance(r["score"], (int, float)) for r in rows)
        assert not any(r["username"] == name for r in rows)

    def test_submit_repairs_legacy_text_score(self, client):
        from models import get_db
        name = "repair_" + uuid.uuid4().hex[:8]
        r = client.post("/api/auth/register", json={"username": name, "password": "pytest_pass"})
        assert r.status_code in (200, 201)
        r = client.post("/api/auth/login", json={"username": name, "password": "pytest_pass"})
        token = r.get_json()["token"]
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE username=?", (name,)).fetchone()["id"]
        db.execute("INSERT INTO leaderboard (user_id, score, age) VALUES (?, ?, ?)", (uid, "abc", 30))
        db.commit()
        db.close()
        r = client.post("/api/leaderboard/submit", headers={"Authorization": "Bearer " + token},
                        json={"score": 10, "age": 30, "ending": "测试", "summary": ""})
        assert r.status_code == 200
        db = get_db()
        row = db.execute("SELECT score FROM leaderboard WHERE user_id=?", (uid,)).fetchone()
        db.close()
        assert row["score"] == 10
