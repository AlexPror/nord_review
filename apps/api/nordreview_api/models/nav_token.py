from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class NavToken(Base):
    __tablename__ = "nav_tokens"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    token: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    project_code: Mapped[str] = mapped_column(String(64))
    project_name: Mapped[str] = mapped_column(String(256))
    module_code: Mapped[str] = mapped_column(String(64))
    module_label: Mapped[str] = mapped_column(String(256), default="")
    profile_slot: Mapped[str | None] = mapped_column(String(16), nullable=True)
    label: Mapped[str] = mapped_column(Text)
    yandex_public_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    yandex_public_path: Mapped[str | None] = mapped_column(Text, nullable=True, unique=True)
    yandex_pdf_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    document_version: Mapped[int] = mapped_column(Integer, default=1)
    document_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    pdf_size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
