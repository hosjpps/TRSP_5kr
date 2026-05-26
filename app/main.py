import os

from fastapi import FastAPI

from app.routers import admin, tasks, users, ws
from app.schemas import HealthOut

app = FastAPI(title="Tasks & Rooms API")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(ws.router)


@app.get("/health", response_model=HealthOut, tags=["system"])
def health() -> HealthOut:
    return HealthOut(status="ok", env=os.getenv("APP_ENV", "local"))
