from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api import auth, profile, vitals, vitals_ws
from backend.core.config import settings
from backend.db.session import Base, engine


app = FastAPI(title=settings.app_name, debug=settings.debug)

origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(profile.router, prefix=settings.api_prefix)
app.include_router(vitals.router, prefix=settings.api_prefix)
app.include_router(vitals_ws.router, prefix=settings.api_prefix)
