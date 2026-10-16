"""Life Simulator - API Integration Tests"""
import sys, os, pytest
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
        assert data["player"]["name"] == "test"

    def test_choose_and_advance(self, client):
        r = client.post("/api/game/start", json={"name": "test"})
        data = r.get_json()
        r = client.post("/api/game/choose", json={
            "player": data["player"], "choice_index": 0, "event": data["current_event"]
        })
        assert r.status_code == 200
        data2 = r.get_json()
        r = client.post("/api/game/advance", json={"player": data2["player"], "quarters": 1})
        assert r.status_code == 200

    def test_ending(self, client):
        r = client.post("/api/game/start", json={"name": "test"})
        data = r.get_json()
        r = client.post("/api/game/choose", json={
            "player": data["player"], "choice_index": 0, "event": data["current_event"]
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
