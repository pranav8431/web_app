import base64
import binascii
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np

# Add legacy SDK root (contains sdk/ and algorithms/) to Python path.
import sys

SDK_ROOT = Path(__file__).resolve().parents[2] / "rppg sdk"
if str(SDK_ROOT) not in sys.path:
    sys.path.insert(0, str(SDK_ROOT))

from sdk.face_detector import FaceDetector  # noqa: E402
from sdk.heart_rate import HeartRate  # noqa: E402
from sdk.roi_extractor import ROIExtractor  # noqa: E402
from sdk.rppg_algorithm import RPPGAlgorithm  # noqa: E402
from sdk.signal_extractor import SignalExtractor  # noqa: E402
from sdk.vitals import BloodPressureEstimator, RespirationEstimator, SpO2Estimator  # noqa: E402


@dataclass
class SessionResult:
    hr_bpm: float | None
    bp_sys: float | None
    bp_dia: float | None
    confidence: float
    quality: float
    progress: float
    face_detected: bool


class VitalsSession:
    MIN_FRAMES = 64
    MIN_FRAMES_RESP = 128

    def __init__(self, fps: float = 30.0, buffer_size: int = 256, window_size: int = 32):
        self.fps = fps
        self.face_detector = FaceDetector()
        self.roi_extractor = ROIExtractor()
        self.signal_extractor = SignalExtractor(buffer_size=buffer_size)
        self.rppg_algorithm = RPPGAlgorithm(window_size=window_size)
        self.heart_rate = HeartRate(smooth_window=7)
        self.spo2_estimator = SpO2Estimator()
        self.resp_estimator = RespirationEstimator()
        self.bp_estimator = BloodPressureEstimator()

        self.frame_count = 0
        self._no_face_count = 0

    def close(self):
        self.face_detector.close()

    def _reset_estimators(self):
        self.signal_extractor.reset()
        self.heart_rate.reset()
        self.spo2_estimator.reset()
        self.resp_estimator.reset()
        self.bp_estimator.reset()

    def process_frame(self, frame: np.ndarray) -> SessionResult:
        self.frame_count += 1

        landmarks = self.face_detector.detect(frame)
        if landmarks is None:
            self._no_face_count += 1
            if self._no_face_count > self.fps:
                self._reset_estimators()
            return SessionResult(
                hr_bpm=None,
                bp_sys=None,
                bp_dia=None,
                confidence=0.0,
                quality=0.0,
                progress=self.progress,
                face_detected=False,
            )

        self._no_face_count = 0
        rgb_mean = self.roi_extractor.extract(frame, landmarks)
        if rgb_mean is None:
            return SessionResult(
                hr_bpm=None,
                bp_sys=None,
                bp_dia=None,
                confidence=0.0,
                quality=0.0,
                progress=self.progress,
                face_detected=True,
            )

        self.signal_extractor.update(rgb_mean)
        if self.signal_extractor.length < self.MIN_FRAMES:
            return SessionResult(
                hr_bpm=None,
                bp_sys=None,
                bp_dia=None,
                confidence=0.2,
                quality=0.3,
                progress=self.progress,
                face_detected=True,
            )

        signal = self.signal_extractor.get_signal()
        pulse = self.rppg_algorithm.process(signal, self.fps)
        bpm = self.heart_rate.compute(pulse, self.fps)
        spo2 = self.spo2_estimator.compute(signal, self.fps)
        bp_sys, bp_dia = self.bp_estimator.compute(pulse, self.fps, bpm)

        quality = min(1.0, self.signal_extractor.length / 300.0)
        confidence = 0.0
        if bpm is not None and bp_sys is not None and bp_dia is not None:
            confidence = min(1.0, 0.5 + quality * 0.5)

        return SessionResult(
            hr_bpm=float(bpm) if bpm is not None else None,
            bp_sys=float(bp_sys) if bp_sys is not None else None,
            bp_dia=float(bp_dia) if bp_dia is not None else None,
            confidence=confidence,
            quality=quality if spo2 is not None else max(quality - 0.1, 0.0),
            progress=self.progress,
            face_detected=True,
        )

    @property
    def progress(self) -> float:
        return min(1.0, self.signal_extractor.length / 300.0)


def decode_frame(frame_payload: str) -> np.ndarray:
    if "," in frame_payload:
        frame_payload = frame_payload.split(",", 1)[1]

    try:
        raw = base64.b64decode(frame_payload)
    except binascii.Error as exc:
        raise ValueError("Invalid base64 frame payload") from exc

    nparr = np.frombuffer(raw, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("Unable to decode image frame")
    return frame


def result_to_message(result: SessionResult) -> dict[str, Any]:
    return {
        "type": "metrics",
        "hr_bpm": result.hr_bpm,
        "bp_sys": result.bp_sys,
        "bp_dia": result.bp_dia,
        "confidence": round(result.confidence, 3),
        "quality": round(result.quality, 3),
        "progress": round(result.progress, 3),
        "face_detected": result.face_detected,
    }
