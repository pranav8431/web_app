# rPPG Wellness App

Full-stack wellness app with webcam-based rPPG estimates.

## Stack

- Frontend: Next.js (React + TypeScript)
- Backend: FastAPI (Python)
- DB: PostgreSQL (Docker) or SQLite (local quick start)
- Auth: JWT access + refresh tokens
- Realtime: WebSocket frame streaming for HR/BP estimates

## Project Layout

- `backend/`: FastAPI API, auth/profile/vitals WebSocket, tests
- `frontend/`: Next.js app (`/login`, `/signup`, `/profile-setup`, `/dashboard`)
- `rppg sdk/`: Existing inference engine (`sdk/`, `algorithms/`, `models/`)

## Local Run (without Docker)

1. Backend

```bash
cd /home/pranav/Desktop/work/web_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

2. Frontend

```bash
cd /home/pranav/Desktop/work/web_app/frontend
cp .env.local.example .env.local
npm install
npm run dev
```

Open:

- `http://localhost:3000` (frontend)
- `http://localhost:8000/docs` (backend docs)

## Docker Run

```bash
cd /home/pranav/Desktop/work/web_app
docker compose up --build
```

Services:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- PostgreSQL: `localhost:5432`

## WebSocket Schema

Connect to: `ws://localhost:8000/api/vitals/ws?token=<access_token>`

Client messages:

- `{ "type": "start", "fps": 30 }`
- `{ "type": "frame", "frame": "data:image/jpeg;base64,..." }`
- `{ "type": "stop" }`

Server messages:

- `ready`, `started`, `metrics`, `final`, `stopped`, `error`

`metrics` payload:

- `hr_bpm`, `bp_sys`, `bp_dia`, `confidence`, `quality`, `progress`, `face_detected`

## Tests

```bash
cd /home/pranav/Desktop/work/web_app
source .venv/bin/activate
python -m pytest backend/tests -q
```

Current coverage includes:

- Auth signup/login/refresh/logout
- Profile validation and BMI math
- Vitals session no-face reset behavior
- Vitals WebSocket lifecycle and persistence path

## Notes

- Estimates are wellness-oriented and not clinical diagnostics.
- Camera access requires HTTPS in production.
