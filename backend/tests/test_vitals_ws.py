import numpy as np

from backend.api import vitals_ws as wsmod
from backend.models.vital_reading import VitalReading


class FakeSession:
    def __init__(self, fps=30.0, *args, **kwargs):
        self.fps = fps

    def close(self):
        return None

    def process_frame(self, _frame):
        class Result:
            hr_bpm = 72.0
            bp_sys = 121.0
            bp_dia = 79.0
            confidence = 0.9
            quality = 0.85
            progress = 0.8
            face_detected = True

        return Result()


def test_vitals_ws_lifecycle_and_save(client, db_session, monkeypatch):
    signup = client.post(
        "/api/auth/signup",
        json={"email": "ws@example.com", "password": "password123"},
    )
    assert signup.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": "ws@example.com", "password": "password123"},
    )
    token = login.json()["access_token"]

    profile = client.put(
        "/api/profile",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "WS", "age": 30, "height_cm": 170, "weight_kg": 70},
    )
    assert profile.status_code == 200

    monkeypatch.setattr(wsmod, "VitalsSession", FakeSession)
    monkeypatch.setattr(wsmod, "decode_frame", lambda _raw: np.zeros((10, 10, 3), dtype=np.uint8))
    monkeypatch.setattr(wsmod, "SessionLocal", lambda: db_session)

    with client.websocket_connect(f"/api/vitals/ws?token={token}") as ws:
        ready = ws.receive_json()
        assert ready["type"] == "ready"

        ws.send_json({"type": "start", "fps": 30})
        started = ws.receive_json()
        assert started["type"] == "started"

        ws.send_json({"type": "frame", "frame": "dummy"})
        metrics = ws.receive_json()
        assert metrics["type"] == "metrics"
        assert metrics["hr_bpm"] == 72.0

        final = ws.receive_json()
        assert final["type"] == "final"
        assert final["saved"] is True

        ws.send_json({"type": "stop"})
        stopped = ws.receive_json()
        assert stopped["type"] == "stopped"

    assert db_session.query(VitalReading).count() == 1
