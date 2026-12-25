import html

from aiogram.fsm.context import FSMContext

from app.bot.texts import button


def esc(text: str) -> str:
    """Foydalanuvchi/baza matnini HTML uchun xavfsiz qiladi."""
    return html.escape(text or "", quote=False)


MENU_KEYS = (
    "btn_daily", "btn_islands", "btn_review", "btn_exam", "btn_rating", "btn_profile", "btn_settings", "btn_app", "btn_invite",
)
MENU_TEXTS: set[str] = {text for k in MENU_KEYS for text in button(k)}


def num(n: int) -> str:
    """9656 -> "9 656"."""
    return f"{n:,}".replace(",", "\u00a0")


def bar(percent: int, cells: int = 10) -> str:
    full = round(percent * cells / 100)
    if percent > 0:
        full = max(full, 1)
    if percent < 100:
        full = min(full, cells - 1)
    return "▰" * full + "▱" * (cells - full)


async def leave_input_state(state: FSMContext) -> None:
    """Menyu bosilganda kutilayotgan kiritishni (masalan, xato xabari) bekor qiladi."""
    if await state.get_state() is not None:
        await state.set_state(None)
