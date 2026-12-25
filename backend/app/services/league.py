"""Haftalik ligalar: Bronza → Kumush → Oltin → Yoqut.

* Hafta — dushanba 00:00 dan (Toshkent). XP shu haftadagi barcha mashqlardan yig‘iladi.
* Hafta oxirida har ligadagi eng yaxshilar (kamida uchlik, ko‘p kishi bo‘lsa — 20%) keyingi ligaga
  o‘tadi; buning uchun kamida MIN_XP kerak. Hafta davomida mashq qilmagan bir pog‘ona tushadi.
* Birinchi uchlikka olmos beriladi.
"""
import asyncio
import math
from datetime import date, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import SessionLocal, local_today
from app.models import LeagueResult, LeagueWeek, User
from app.services import gems
from app.services.rating import monday_of, user_rank, user_week_xp, week_start_utc, weekly_leaderboard

LEAGUES = ["Bronza", "Kumush", "Oltin", "Yoqut"]
TOP = len(LEAGUES) - 1
MIN_XP = 100
PRIZES = [60, 40, 20]

_lock = asyncio.Lock()
_checked: date | None = None   # shu dushanba uchun yakun tekshirilgan (bazani har so‘rovda bezovta qilmaymiz)


def promote_count(players: int) -> int:
    return max(3, math.ceil(players * .2))


async def settle(session: AsyncSession, today: date | None = None) -> int:
    """O‘tgan hafta yakunini chiqaradi (bir marta). Ligasi o‘zgarganlar sonini qaytaradi."""
    prev = monday_of(today or local_today()) - timedelta(days=7)
    if await session.get(LeagueWeek, prev):
        return 0
    first_run = not await session.scalar(select(func.count()).select_from(LeagueWeek))
    session.add(LeagueWeek(week_start=prev))
    await session.flush()
    if first_run:
        return 0   # ligalar endi boshlandi: avvalgi hafta hisobga olinmaydi

    moved = 0
    played: set[int] = set()
    boards = {n: await weekly_leaderboard(session, limit=None, league=n, monday=prev) for n in range(len(LEAGUES))}
    for tier, rows in boards.items():
        up = promote_count(len(rows))
        for r in rows:
            played.add(r.user_id)
            new = tier + 1 if tier < TOP and r.rank <= up and r.xp >= MIN_XP else tier
            prize = PRIZES[r.rank - 1] if r.rank <= len(PRIZES) and r.xp >= MIN_XP else 0
            if prize:
                await gems.earn(session, r.user_id, prize, "liga", f"liga:{prev.isoformat()}")
            session.add(LeagueResult(user_id=r.user_id, week_start=prev, league=tier, new_league=new,
                                     rank=r.rank, xp=r.xp, gems=prize))
            if new != tier:
                await session.execute(update(User).where(User.id == r.user_id).values(league=new))
                moved += 1
    idle = await session.execute(select(User.id, User.league).where(User.league > 0))
    for uid, tier in idle.all():
        if uid in played:
            continue
        session.add(LeagueResult(user_id=uid, week_start=prev, league=tier, new_league=tier - 1))
        await session.execute(update(User).where(User.id == uid).values(league=tier - 1))
        moved += 1
    await session.flush()
    return moved


async def ensure_settled() -> None:
    """Yangi hafta boshlangan bo‘lsa, yakunni chiqaradi (o‘z sessiyasida)."""
    global _checked
    monday = monday_of(local_today())
    if _checked == monday:
        return
    async with _lock:
        if _checked == monday:
            return
        async with SessionLocal() as session:
            await settle(session)
            await session.commit()
        _checked = monday


def ends_at():
    return week_start_utc(monday_of(local_today()) + timedelta(days=7))


async def view(session: AsyncSession, user: User) -> dict:
    rows = await weekly_leaderboard(session, limit=50, league=user.league)
    last = await session.scalar(select(LeagueResult).where(
        LeagueResult.user_id == user.id, LeagueResult.seen.is_(False),
        LeagueResult.week_start == monday_of(local_today()) - timedelta(days=7)))
    return {
        "league": {"tier": user.league, "name": LEAGUES[user.league],
                   "next": LEAGUES[user.league + 1] if user.league < TOP else None,
                   "promote": promote_count(len(rows)), "min_xp": MIN_XP, "all": LEAGUES},
        "rows": [{"rank": r.rank, "name": r.name, "xp": r.xp, "is_me": r.user_id == user.id} for r in rows],
        "me": {"rank": await user_rank(session, user.id, user.league), "xp": await user_week_xp(session, user.id)},
        "last": {"rank": last.rank, "xp": last.xp, "gems": last.gems, "from": LEAGUES[last.league],
                 "to": LEAGUES[last.new_league], "to_tier": last.new_league,
                 "moved": last.new_league - last.league} if last else None,
    }


async def mark_seen(session: AsyncSession, user: User) -> None:
    await session.execute(update(LeagueResult).where(LeagueResult.user_id == user.id).values(seen=True))
