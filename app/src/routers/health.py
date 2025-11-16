from database import engine
from fastapi import APIRouter
from sqlalchemy import text
from sqlmodel import Session

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check():
    try:
        with Session(engine) as db:
            db.exec(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception:
        return {"status": "unhealthy", "database": "disconnected"}
