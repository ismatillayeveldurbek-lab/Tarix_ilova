"""Kunlik vazifalar va sandiq. Uchala vazifa bajarilsa, sandiq ochiladi (kuniga bir marta)."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import local_today
from app.models import GameSession, GemEntry, User
from app.services import gems, xp
from app.services.daily import answers_today, local_midnight_utc
from app.services.facts import get_daily_stat

COMBO_GOAL = 5
CARD_GOAL = 12
CHEST_GEMS = 40
CHEST_XP = 30


class QuestError(Exception):
    pass


def _chest_key() -> str:
    return f"sandiq:{local_today().isoformat()}"


async def _best_combo(session: AsyncSession, user_id: int) -> int:
    states = await session.scalars(select(GameSession.state).where(
        GameSession.user_id == user_id, GameSession.started_at >= local_midnight_utc()))
    return max((int(s.get("best_combo", 0)) for s in states), default=0)


async def daily_quests(session: AsyncSession, user: User) -> dict:
    stat = await get_daily_stat(session, user.id)
    n = settings.daily_question_count
    raw = [
        ("savol", f"{n} ta savol yeching", await answers_today(session, user.id), n),
        ("oyin", f"O‘yinda {COMBO_GOAL} ta ketma-ket toping", await _best_combo(session, user.id), COMBO_GOAL),
        ("karta", f"{CARD_GOAL} ta kartochkani takrorlang", stat.cards_reviewed if stat else 0, CARD_GOAL),
    ]
    items = [{"key": k, "title": t, "done": min(d, g), "goal": g} for k, t, d, g in raw]
    opened = await session.scalar(select(GemEntry.id).where(
        GemEntry.user_id == user.id, GemEntry.key == _chest_key()))
    return {
        "items": items,
        "chest": {"ready": all(i["done"] >= i["goal"] for i in items), "opened": opened is not None,
                  "gems": CHEST_GEMS, "xp": CHEST_XP},
    }


async def open_chest(session: AsyncSession, user: User) -> dict:
    q = await daily_quests(session, user)
    if q["chest"]["opened"]:
        raise QuestError("Bugungi sandiq ochilgan. Ertaga yangisi keladi")
    if not q["chest"]["ready"]:
        raise QuestError("Avval uchala vazifani bajaring")
    got = await gems.earn(session, user.id, CHEST_GEMS, "sandiq", _chest_key())
    return {"gems": got, "xp": await xp.award(session, user.id, CHEST_XP, "sandiq")}
