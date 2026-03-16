import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.db.session import SessionLocal
from backend.models.profile import Profile
from backend.models.user import User
from backend.models.vital_reading import VitalReading
from backend.services.vitals_session import VitalsSession, decode_frame, result_to_message


router = APIRouter(prefix="/vitals", tags=["vitals"])


def _user_from_ws_token(token: str, db: Session) -> User | None:
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        if payload.get("type") != "access":
            return None
    except JWTError:
        return None

    return db.query(User).filter(User.email == payload.get("sub")).first()


@router.websocket("/ws")
async def vitals_ws(websocket: WebSocket):
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=1008)
        return

    db = SessionLocal()
    user = _user_from_ws_token(token, db)
    if not user:
        db.close()
        await websocket.close(code=1008)
        return

    await websocket.accept()
    session = VitalsSession()

    try:
        await websocket.send_json({"type": "ready", "message": "Send start then frame messages"})
        while True:
            raw = await websocket.receive_text()
            message = json.loads(raw)
            msg_type = message.get("type")

            if msg_type == "start":
                fps = float(message.get("fps", 30.0))
                session.close()
                session = VitalsSession(fps=fps)
                await websocket.send_json({"type": "started", "fps": fps})
                continue

            if msg_type == "frame":
                frame_raw = message.get("frame")
                if not frame_raw:
                    await websocket.send_json({"type": "error", "message": "frame is required"})
                    continue

                try:
                    frame = decode_frame(frame_raw)
                except ValueError as exc:
                    await websocket.send_json({"type": "error", "message": str(exc)})
                    continue

                result = session.process_frame(frame)
                await websocket.send_json(result_to_message(result))

                should_save = (
                    result.hr_bpm is not None
                    and result.bp_sys is not None
                    and result.bp_dia is not None
                    and result.progress >= 0.67
                )
                if should_save:
                    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
                    reading = VitalReading(
                        user_id=user.id,
                        hr_bpm=result.hr_bpm,
                        bp_sys=result.bp_sys,
                        bp_dia=result.bp_dia,
                        confidence=result.confidence,
                        quality=result.quality,
                        bmi_snapshot=profile.bmi if profile else None,
                    )
                    db.add(reading)
                    db.commit()

                    await websocket.send_json({"type": "final", "saved": True})
                continue

            if msg_type == "stop":
                await websocket.send_json({"type": "stopped"})
                break

            await websocket.send_json({"type": "error", "message": "Unsupported message type"})

    except WebSocketDisconnect:
        pass
    finally:
        session.close()
        db.close()
