"""Haftalik reyting. Ball (XP): to‘g‘ri javob — 10, noto‘g‘ri — 1 (harakat uchun)."""
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import case, func, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import local_today
from app.models import Answer, User, XpBonus

XP_CORRECT = 10
XP_WRONG = 1


def monday_of(day: date) -> date:
    return day - timedelta(days=day.weekday())


def week_start_utc(monday: date | None = None) -> datetime:
    """Hafta boshi (dushanba 00:00, Toshkent vaqti) — UTC’da. Sana berilmasa — joriy hafta."""
    monday = monday or monday_of(local_today())
    return datetime.combine(monday, time.min, settings.tz).astimezone(UTC).replace(tzinfo=None)


@dataclass
class RatingRow:
    rank: int
    user_id: int
    name: str
    xp: int


def xp_for(is_correct: bool) -> int:
    return XP_CORRECT if is_correct else XP_WRONG


def _week_xp(monday: date | None = None):
    """Haftadagi XP: javoblar + bonuslar (masalan, taklif uchun). Ustunlar: user_id, xp."""
    monday = monday or monday_of(local_today())
    since, until = week_start_utc(monday), week_start_utc(monday + timedelta(days=7))
    answers = select(
        Answer.user_id.label("user_id"),
        case((Answer.is_correct.is_(True), XP_CORRECT), else_=XP_WRONG).label("xp"),
    ).where(Answer.answered_at >= since, Answer.answered_at < until)
    bonuses = select(XpBonus.user_id.label("user_id"), XpBonus.amount.label("xp")).where(
        XpBonus.created_at >= since, XpBonus.created_at < until)
    u = union_all(answers, bonuses).subquery()
    return select(u.c.user_id, func.sum(u.c.xp).label("xp")).group_by(u.c.user_id).subquery()


async def weekly_leaderboard(session: AsyncSession, limit: int | None = 50, league: int | None = None,
                             monday: date | None = None) -> list[RatingRow]:
    """Haftalik jadval. league berilsa — faqat shu ligadagilar."""
    w = _week_xp(monday)
    q = select(User.id, User.full_name, w.c.xp).join(w, w.c.user_id == User.id).order_by(w.c.xp.desc(), User.id)
    if league is not None:
        q = q.where(User.league == league)
    rows = await session.execute(q.limit(limit) if limit else q)
    return [RatingRow(i, uid, name or "Foydalanuvchi", int(x)) for i, (uid, name, x) in enumerate(rows, 1)]


async def user_week_xp(session: AsyncSession, user_id: int) -> int:
    w = _week_xp()
    return int(await session.scalar(select(w.c.xp).where(w.c.user_id == user_id)) or 0)


async def user_rank(session: AsyncSession, user_id: int, league: int | None = None) -> int | None:
    """Foydalanuvchining shu haftadagi o‘rni (XP bo‘lmasa None). league berilsa — o‘z ligasida."""
    w = _week_xp()
    my_xp = int(await session.scalar(select(w.c.xp).where(w.c.user_id == user_id)) or 0)
    if my_xp == 0:
        return None
    q = select(func.count()).select_from(w).where(
        (w.c.xp > my_xp) | ((w.c.xp == my_xp) & (w.c.user_id < user_id)))
    if league is not None:
        q = q.join(User, User.id == w.c.user_id).where(User.league == league)
    higher = await session.scalar(q)
    return (higher or 0) + 1
