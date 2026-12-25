"""Olmoslar: kirim-chiqim daftari (gem_entries). Qoldiq — yozuvlar yig‘indisi.

* mashq  — testdagi har to‘g‘ri javobga 1, o‘yin va imtihonda har 2 tasiga 1 (kuniga ko‘pi bilan 50);
* sandiq — kunlik uchta vazifa bajarilganda;
* liga   — haftani birinchi uchlikda tugatganda;
* himoya — sarf: seriya himoyasi.
"""
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import utcnow
from app.models import GemEntry, User
from app.services.daily import local_midnight_utc

PRACTICE_CAP = 50        # mashqlardan kuniga ko‘pi bilan
FREEZE_COST = 100
FREEZE_MAX = 2


class GemError(Exception):
    pass


async def balance(session: AsyncSession, user_id: int) -> int:
    return int(await session.scalar(select(func.sum(GemEntry.amount)).where(GemEntry.user_id == user_id)) or 0)


async def earn(session: AsyncSession, user_id: int, amount: int, reason: str, key: str, cap: int | None = None) -> int:
    """Olmos beradi va berilgan miqdorni qaytaradi. Shu `key` bilan avval berilgan bo‘lsa —
    qayta bermaydi, avvalgi miqdorni qaytaradi (so‘rov takrorlansa ham natija bir xil)."""
    old = await session.scalar(select(GemEntry).where(GemEntry.user_id == user_id, GemEntry.key == key))
    if old is not None:
        return old.amount
    if cap is not None:
        today = int(await session.scalar(select(func.sum(GemEntry.amount)).where(
            GemEntry.user_id == user_id, GemEntry.reason == reason,
            GemEntry.created_at >= local_midnight_utc())) or 0)
        amount = min(amount, cap - today)
    if amount <= 0:
        return 0
    session.add(GemEntry(user_id=user_id, amount=amount, reason=reason, key=key))
    await session.flush()
    return amount


async def practice(session: AsyncSession, user_id: int, amount: int, key: str) -> int:
    return await earn(session, user_id, amount, "mashq", key, cap=PRACTICE_CAP)


async def buy_freeze(session: AsyncSession, user: User) -> None:
    """Seriya himoyasi: bir kun mashq qilinmasa, seriya uzilmaydi."""
    await session.refresh(user, with_for_update=True)  # ikki marta bosilsa ham bir marta yechiladi
    if user.freezes >= FREEZE_MAX:
        raise GemError(f"Himoya {FREEZE_MAX} tadan oshmaydi")
    if await balance(session, user.id) < FREEZE_COST:
        raise GemError("Olmos yetarli emas")
    session.add(GemEntry(user_id=user.id, amount=-FREEZE_COST, reason="himoya", key=f"himoya:{utcnow().isoformat()}"))
    user.freezes += 1
    await session.flush()
