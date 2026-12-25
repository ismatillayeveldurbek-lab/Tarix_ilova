"""Profil, liga, imtihon (Mini App’ga yo‘naltirish), "Tarixda bugun"."""
from datetime import timedelta

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards import list_kb, webapp_button_kb
from app.bot.texts import button, t
from app.bot.utils import bar, esc, leave_input_state, num
from app.db import local_today, utcnow
from app.models import User
from app.services import gems, league
from app.services.exam import expected_questions, get_active_config
from app.services.history import events_for, format_post
from app.services.progress import overall_percent, recommendation, topic_progress, weak_topics
from app.services.rating import user_rank, user_week_xp
from app.services.review import due_count
from app.services.stats import answer_totals
from app.services.streak import effective_streak
from app.services.xp import level_info, total_xp

router = Router(name="menu")
MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}
LEAGUE_ROWS = 10


@router.message(F.text.in_(button("btn_profile")))
async def profile(message: Message, user: User, session: AsyncSession, state: FSMContext) -> None:
    await leave_input_state(state)
    total, correct = await answer_totals(session, user.id)
    items = await topic_progress(session, user.id)
    level = level_info(await total_xp(session, user.id))
    rank = await user_rank(session, user.id, user.league)
    place = (t("profile_place", rank=rank, xp=num(await user_week_xp(session, user.id))) if rank
             else t("profile_no_place"))
    text = t(
        "profile", name=esc(user.full_name or "Profil"),
        level=level["level"], left=num(level["left"]), bar=bar(level["percent"]),
        streak=effective_streak(user), best=user.streak_best, freezes=user.freezes,
        gems=num(await gems.balance(session, user.id)), league=league.LEAGUES[user.league], place=place,
        total=num(total), percent=round(100 * correct / total) if total else 0,
        mastery=overall_percent(items), due=await due_count(session, user.id),
    )
    weak = weak_topics(items)
    kb = None
    if weak:
        text += t("weak_title")
        kb = list_kb([(f"{w.accuracy}% · {w.name}", f"tp:{w.id}") for w in weak])
    else:
        rec = recommendation(items)
        if rec:
            text += t("new_topic_hint", name=esc(rec["name"]))
            kb = list_kb([(f"▶️ {rec['name']}", f"tp:{rec['id']}")])
    await message.answer(text, reply_markup=kb)


def time_left(delta: timedelta) -> str:
    hours = max(0, int(delta.total_seconds() // 3600))
    days, hours = divmod(hours, 24)
    if days:
        return f"{days} kun {hours} soat" if hours else f"{days} kun"
    return f"{hours} soat" if hours else "1 soatdan kam"


def league_text(data: dict, left: str) -> str:
    lg, rows = data["league"], data["rows"]
    lines = [
        t("league_title", name=lg["name"]),
        t("league_up", promote=lg["promote"], next=lg["next"], min_xp=lg["min_xp"]) if lg["next"] else t("league_top"),
        t("league_ends", left=left), "",
    ]
    if not rows:
        return "\n".join([*lines, t("league_empty")])

    def line(rank: int, name: str, xp: int, me: bool) -> str:
        who = f"<b>{esc(name)}</b>" if me else esc(name)
        return f"{MEDALS.get(rank, f'{rank}.')} {who} — {num(xp)} XP" + (" 👈" if me else "")

    for r in rows[:LEAGUE_ROWS]:
        lines.append(line(r["rank"], r["name"], r["xp"], r["is_me"]))
        if lg["next"] and r["rank"] == lg["promote"] and len(rows) > lg["promote"]:
            lines.append(t("league_line", next=lg["next"]))
    me = data["me"]
    if not me["rank"]:
        lines += ["", t("league_you_none")]
    elif me["rank"] > LEAGUE_ROWS:
        lines += ["…", line(me["rank"], "Siz", me["xp"], True)]
    return "\n".join(lines)


@router.message(F.text.in_(button("btn_rating")))
async def rating(message: Message, user: User, session: AsyncSession, state: FSMContext) -> None:
    await leave_input_state(state)
    data = await league.view(session, user)
    await message.answer(
        league_text(data, time_left(league.ends_at() - utcnow())),
        reply_markup=webapp_button_kb(t("btn_league_app"), "rating"),
    )


@router.message(F.text.in_(button("btn_exam")))
async def exam(message: Message, user: User, session: AsyncSession, state: FSMContext) -> None:
    await leave_input_state(state)
    config = await get_active_config(session)
    if config is None:
        await message.answer(t("exam_not_configured"))
        return
    kb = webapp_button_kb(t("btn_open_exam"), "exam")
    text = t("exam_open", name=esc(config.name), count=await expected_questions(session, config),
             minutes=config.duration_minutes)
    await message.answer(text if kb else text + "\n\n" + t("webapp_missing"), reply_markup=kb)


@router.message(Command("bugun"))
async def history_today(message: Message, user: User, session: AsyncSession) -> None:
    today = local_today()
    events = await events_for(session, today)
    if not events:
        await message.answer(t("history_none"))
        return
    await message.answer(format_post(events, today))
