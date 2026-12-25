"""Bot tugmalari."""
from urllib.parse import urlencode

from aiogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo,
)

from app.bot.texts import t
from app.config import settings

Row = list[InlineKeyboardButton]


def webapp(path: str = "") -> WebAppInfo | None:
    """Mini App manzili. path — ilova ichidagi sahifa, masalan "exam"."""
    if not settings.webapp_url:
        return None
    return WebAppInfo(url=settings.webapp_url.rstrip("/") + "/" + (f"#/{path}" if path else ""))


def main_menu() -> ReplyKeyboardMarkup:
    """Pastdagi menyu.

    "Ilovani ochish" bu yerda oddiy matn: Telegram pastki menyudan ochilgan ilovaga foydalanuvchi
    ma’lumotini (initData) bermaydi. Bot javobidagi xabar ostidagi tugma esa beradi.
    """
    rows = [
        [t("btn_daily", n=settings.daily_question_count), t("btn_islands")],
        [t("btn_review"), t("btn_exam")],
        [t("btn_rating"), t("btn_profile")],
        [t("btn_invite"), t("btn_settings")],
    ]
    if settings.webapp_url:
        rows.insert(0, [t("btn_app")])
    return ReplyKeyboardMarkup(
        resize_keyboard=True, is_persistent=True,
        keyboard=[[KeyboardButton(text=x) for x in row] for row in rows],
    )


def _btn(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def app_row(text: str, path: str = "") -> list[Row]:
    """Ilovani ochadigan tugma qatori (ilova manzili sozlanmagan bo‘lsa — bo‘sh)."""
    info = webapp(path)
    return [[InlineKeyboardButton(text=text, web_app=info)]] if info else []


def webapp_button_kb(text: str, path: str = "") -> InlineKeyboardMarkup | None:
    rows = app_row(text, path)
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


def list_kb(items: list[tuple[str, str]], extra: list[Row] | None = None) -> InlineKeyboardMarkup | None:
    """items: [(matn, callback_data), ...] — har biri alohida qatorda."""
    rows = [[_btn(text, data)] for text, data in items] + (extra or [])
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


def reminder_kb() -> InlineKeyboardMarkup:
    return list_kb([(t("btn_start_daily"), "daily:start")], app_row(t("btn_app")))


def island_kb(key: int, has_next: bool) -> InlineKeyboardMarkup:
    items = [(t("btn_go"), f"ig:{key}")] if has_next else []
    return list_kb([*items, (t("btn_topics"), f"it:{key}:0"), (t("btn_back"), "is:all")])


def topics_kb(key: int, items: list[tuple[str, str]], page: int, pages: int) -> InlineKeyboardMarkup:
    """Mavzular sahifalab chiqadi: Telegram bitta xabarga 100 tadan ko‘p tugma qo‘ymaydi."""
    nav: list[Row] = []
    if pages > 1:
        nav = [[_btn("◀️", f"it:{key}:{(page - 1) % pages}"), _btn("▶️", f"it:{key}:{(page + 1) % pages}")]]
    return list_kb(items, [*nav, [_btn(t("btn_back"), f"is:{key}")]])


def answer_kb(question_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        _btn(letter.upper(), f"ans:{question_id}:{letter}") for letter in "abcd"
    ]])


def after_answer_kb(question_id: int, last: bool) -> InlineKeyboardMarkup:
    return list_kb([(t("btn_finish" if last else "btn_next"), "nxt"), (t("btn_report"), f"rep:{question_id}")])


def report_only_kb(question_id: int) -> InlineKeyboardMarkup:
    return list_kb([(t("btn_report"), f"rep:{question_id}")])


def continue_kb() -> InlineKeyboardMarkup:
    return list_kb([(t("btn_continue"), "nxt")])


def settings_kb() -> InlineKeyboardMarkup:
    return list_kb([(t("btn_toggle_reminder"), "set:reminder")], app_row(t("btn_open_profile"), "profile"))


def report_admin_kb(report_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        _btn("✅ Tuzatildi", f"rs:fixed:{report_id}"),
        _btn("❌ Rad etish", f"rs:rejected:{report_id}"),
    ], [
        _btn("🚫 Savolni o‘chirish", f"rs:off:{report_id}"),
    ]])


def invite_kb(link: str) -> InlineKeyboardMarkup:
    """Telegram’ning "ulashish" oynasini ochadigan tugma."""
    url = "https://t.me/share/url?" + urlencode({"url": link, "text": t("share_text")})
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t("btn_share"), url=url)]])
