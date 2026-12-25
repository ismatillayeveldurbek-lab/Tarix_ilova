"""Mukofotlar: olmos hisobi va haftalik ligalar. Hammasi serverda hisoblanadi."""
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base, utcnow


class GemEntry(Base):
    """Olmos kirim-chiqimi. Qoldiq — shu yozuvlar yig‘indisi.

    `key` bir mukofot ikki marta berilmasligini kafolatlaydi: "dars:15", "sandiq:2026-12-25".
    """

    __tablename__ = "gem_entries"
    __table_args__ = (UniqueConstraint("user_id", "key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    amount: Mapped[int] = mapped_column(Integer)          # sarflanganda manfiy
    reason: Mapped[str] = mapped_column(String(16))       # mashq | sandiq | liga | himoya
    key: Mapped[str] = mapped_column(String(48))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)


class LeagueWeek(Base):
    """Yakuni chiqarilgan hafta (dushanba sanasi) — ikki marta hisoblanmasin."""

    __tablename__ = "league_weeks"

    week_start: Mapped[date] = mapped_column(Date, primary_key=True)
    settled_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class LeagueResult(Base):
    """Foydalanuvchining tugagan haftadagi natijasi (ilovada bir marta ko‘rsatiladi)."""

    __tablename__ = "league_results"
    __table_args__ = (UniqueConstraint("user_id", "week_start"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    week_start: Mapped[date] = mapped_column(Date)
    league: Mapped[int] = mapped_column(Integer)          # o‘sha haftadagi liga
    new_league: Mapped[int] = mapped_column(Integer)      # keyingi haftadagi liga
    rank: Mapped[int] = mapped_column(Integer, default=0) # 0 — mashq qilmagan
    xp: Mapped[int] = mapped_column(Integer, default=0)
    gems: Mapped[int] = mapped_column(Integer, default=0)
    seen: Mapped[bool] = mapped_column(Boolean, default=False)
