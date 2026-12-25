"""/start buyrug‘i (referal havolasi bilan ham) va "Ilovani ochish"."""
import logging
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.filters import CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile, InlineKeyboardMarkup, Message
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards import main_menu, webapp_button_kb
from app.bot.referral import notify_joined
from app.bot.texts import button, t
from app.bot.utils import esc, leave_input_state, num
from app.config import settings
from app.models import Question, User
from app.services.referrals import parse_ref, register_referral

router = Router(name="start")
log = logging.getLogger(__name__)

BANNER = Path(__file__).parent.parent / "media" / "salom.jpg"
_banner_id: dict[int, str] = {}   # bot id -> Telegram’dagi fayl ID’si: rasm faqat birinchi marta yuklanadi


async def send_welcome(message: Message, text: str, kb: InlineKeyboardMarkup | None) -> None:
    """Rasmli salom. Rasm yuborilmasa ham matn boradi."""
    try:
        sent = await message.answer_photo(_banner_id.get(message.bot.id) or FSInputFile(BANNER), caption=text, reply_markup=kb)
        if getattr(sent, "photo", None):
            _banner_id[message.bot.id] = sent.photo[-1].file_id
    except Exception as e:  # noqa: BLE001
        log.warning("Salom rasmi yuborilmadi: %s", e)
        _banner_id.pop(message.bot.id, None)
        await message.answer(text, reply_markup=kb)


@router.message(CommandStart())
async def cmd_start(
    message: Message, command: CommandObject, user: User, session: AsyncSession, state: FSMContext, bot: Bot
) -> None:
    await leave_input_state(state)
    questions = await session.scalar(select(func.count()).select_from(Question).where(Question.is_active.is_(True)))
    await send_welcome(message, t("welcome", questions=num(questions or 0)), webapp_button_kb(t("btn_app")))
    await message.answer(t("menu_hint"), reply_markup=main_menu())

    referral = await register_referral(session, user, parse_ref(command.args))
    if referral:
        inviter = await session.get(User, referral.inviter_id)
        await message.answer(t(
            "ref_welcome", name=esc(inviter.full_name or "do‘stingiz"),
            min=settings.referral_min_answers, xp=settings.referral_xp_invited,
        ))
        await notify_joined(bot, session, referral)


@router.message(F.text.in_(button("btn_app")))
async def open_app(message: Message, state: FSMContext) -> None:
    await leave_input_state(state)
    kb = webapp_button_kb(t("btn_app"))
    await message.answer(t("app_open") if kb else t("webapp_missing"), reply_markup=kb)
