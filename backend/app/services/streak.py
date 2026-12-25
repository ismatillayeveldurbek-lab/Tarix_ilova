"""Kunlik streak: ketma-ket necha kun faol bo‘lganini hisoblaydi.

Seriya himoyasi (`User.freezes`, olmosga olinadi): o‘tkazib yuborilgan har kun uchun bittasi
sarflanadi va seriya uzilmaydi.
"""
from datetime import date

from app.db import local_today
from app.models import User


def missed_days(user: User, today: date) -> int | None:
    """Oxirgi faol kundan beri (bugunni hisobga olmay) o‘tkazib yuborilgan kunlar."""
    if not user.last_active_date:
        return None
    return max(0, (today - user.last_active_date).days - 1)


def _freezes(user: User) -> int:
    return getattr(user, "freezes", 0) or 0


def touch_streak(user: User, today: date | None = None) -> bool:
    """Bugungi faollikni belgilaydi. Streak oshgan bo‘lsa True qaytaradi."""
    today = today or local_today()
    if user.last_active_date == today:
        return False
    missed = missed_days(user, today)
    if missed is not None and missed <= _freezes(user):
        if missed:
            user.freezes -= missed
        user.streak_current += 1
    else:
        user.streak_current = 1
    user.streak_best = max(user.streak_best, user.streak_current)
    user.last_active_date = today
    return True


def effective_streak(user: User, today: date | None = None) -> int:
    """Ko‘rsatish uchun: kecha yoki bugun faol bo‘lmagan bo‘lsa, ketma-ketlik uzilgan (0)."""
    today = today or local_today()
    missed = missed_days(user, today)
    if missed is not None and missed <= _freezes(user):
        return user.streak_current
    return 0
