import numpy as np

import backend.services.vitals_session as vs


class FakeFaceDetector:
    def __init__(self):
        self.face = None

    def detect(self, _frame):
        return self.face

    def close(self):
        return None


class FakeROIExtractor:
    def extract(self, _frame, _landmarks):
        return np.array([100.0, 90.0, 80.0])


class FakeSignalExtractor:
    def __init__(self, buffer_size=256):
        self.length = 0
        self.reset_count = 0

    def update(self, _rgb):
        self.length += 1

    def get_signal(self):
        return np.zeros((64, 3))

    def reset(self):
        self.length = 0
        self.reset_count += 1


class FakeRPPGAlgorithm:
    def __init__(self, window_size=32):
        pass

    def process(self, _signal, _fps):
        return np.zeros(64)


class FakeHeartRate:
    def __init__(self, smooth_window=7):
        self.reset_count = 0

    def compute(self, _pulse, _fps):
        return 72.0

    def reset(self):
        self.reset_count += 1


class FakeEstimator:
    def __init__(self, *args, **kwargs):
        self.reset_count = 0

    def compute(self, *args, **kwargs):
        if len(args) >= 3:
            return (120.0, 80.0)
        return 98.0

    def reset(self):
        self.reset_count += 1


def test_no_face_reset_behavior(monkeypatch):
    monkeypatch.setattr(vs, "FaceDetector", FakeFaceDetector)
    monkeypatch.setattr(vs, "ROIExtractor", FakeROIExtractor)
    monkeypatch.setattr(vs, "SignalExtractor", FakeSignalExtractor)
    monkeypatch.setattr(vs, "RPPGAlgorithm", FakeRPPGAlgorithm)
    monkeypatch.setattr(vs, "HeartRate", FakeHeartRate)
    monkeypatch.setattr(vs, "SpO2Estimator", FakeEstimator)
    monkeypatch.setattr(vs, "RespirationEstimator", FakeEstimator)
    monkeypatch.setattr(vs, "BloodPressureEstimator", FakeEstimator)

    session = vs.VitalsSession(fps=5)
    frame = np.zeros((100, 100, 3), dtype=np.uint8)

    for _ in range(7):
        result = session.process_frame(frame)
        assert result.face_detected is False

    assert session.signal_extractor.reset_count >= 1
    assert session.heart_rate.reset_count >= 1


def test_decode_frame_invalid_payload():
    try:
        vs.decode_frame("not-base64")
    except ValueError:
        assert True
        return
    assert False, "Expected ValueError for invalid payload"
