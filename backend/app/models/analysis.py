from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import String, Text, JSON, Float
from sqlalchemy.orm import Mapped, mapped_column
from app.database.session import Base

def now():
    return datetime.now(timezone.utc).isoformat()

class Analysis(Base):
    __tablename__ = 'analyses'
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    project_name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    guidance: Mapped[str] = mapped_column(Text, default='')
    parent_id: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default='PROCESSANDO')
    stage: Mapped[str] = mapped_column(String, default='NA_FILA')
    created_at: Mapped[str] = mapped_column(String, default=now)
    reviewed_at: Mapped[str | None] = mapped_column(String, nullable=True)
    review_notes: Mapped[str] = mapped_column(Text, default='')
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)

def serialize(a):
    data = {c.name: getattr(a, c.name) for c in a.__table__.columns}
    data['requirement_count'] = len((a.result or {}).get('specification', {}).get('requirements', []))
    return data
