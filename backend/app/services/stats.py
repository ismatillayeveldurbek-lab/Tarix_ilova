"""Foydalanuvchi statistikasi: bosh sahifa va profil uchun."""
from sqlalchemy import Integer, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Answer


async def answer_totals(session: AsyncSession, user_id: int) -> tuple[int, int]:
    total, correct = (await session.execute(
        select(func.count(), func.coalesce(func.sum(cast(Answer.is_correct, Integer)), 0))
        .where(Answer.user_id == user_id)
    )).one()
    return int(total), int(correct)
