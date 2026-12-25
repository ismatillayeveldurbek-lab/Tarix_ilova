"""Test oqimi: orol va mavzu tanlash -> savollar -> javob + izoh -> yakuniy natija.

Joriy test holati FSM (aiogram xotirasi) ichida saqlanadi:
    quiz = {"key": "a1b2", "ids": [...], "idx": 0, "marks": [True, False], "answered": False,
            "source": "practice", "again": "tp:12"}
marks — berilgan javoblar (to‘g‘ri/xato), again — "Yana mashq" tugmasi bosilganda ishlaydigan amal.
"""
import logging
from uuid import uuid4

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards import (
    after_answer_kb, answer_kb, app_row, island_kb, list_kb, main_menu, report_only_kb, topics_kb,
)
from app.bot.referral import notify_activated
from app.bot.texts import button, t
from app.bot.utils import bar, esc, leave_input_state
from app.config import settings
from app.models import Media, Question, User
from app.services import gems, islands, quests
from app.services.daily import daily_question_ids
from app.services.media import media_id
from app.services.progress import TopicProgress, topic_progress
from app.services.quiz import get_question, pick_question_ids, record_answer, split_source
from app.services.rating import xp_for
from app.services.review import due_question_ids
from app.services.streak import effective_streak
from app.services.xp import actions_today

router = Router(name="quiz")
log = logging.getLogger(__name__)

ICONS = {"ziggurat": "🏛", "fortress": "🏰", "registon": "🕌", "ship": "⛵️", "rocket": "🚀"}
TOPICS_PER_PAGE = 8


# ---------- Ko‘rinish ----------

def strip(marks: list[bool], total: int) -> str:
    """Test yo‘li: 🟩🟥⬜️⬜️"""
    return "".join("🟩" if m else "🟥" for m in marks) + "⬜️" * (total - len(marks))


def format_question(q: Question, quiz: dict) -> str:
    total = len(quiz["ids"])
    meta = "" if q.asks_time else (q.topic.name if q.topic else "")  # vaqt savolida mavzu ko‘rsatilmaydi
    lines = [t("question_header", n=quiz["idx"] + 1, total=total, strip=strip(quiz["marks"], total))]
    if meta:
        lines.append(f"<i>{esc(meta)}</i>")
    lines += ["", f"<b>{esc(q.text)}</b>", ""]
    lines += [f"<b>{letter.upper()})</b> {esc(text)}" for letter, text in q.options.items()]
    return "\n".join(lines)


def format_result(q: Question, chosen: str) -> str:
    if chosen == q.correct_option:
        lines = [t("correct")]
    else:
        lines = [
            t("wrong", letter=q.correct_option.upper(),
              answer=esc(q.option(q.correct_option))),
            t("your_answer", letter=chosen.upper()),
        ]
    text, source = split_source(q.explanation)
    if text:
        lines += ["", t("explanation", text=esc(text))]
    if source:
        lines += ["", t("source", text=esc(source))]
    return "\n".join(lines)


# ---------- Testni boshlash ----------

async def start_quiz(
    message: Message, state: FSMContext, user: User, session: AsyncSession,
    ids: list[int], again: str, source: str = "practice",
) -> None:
    if not ids:
        await message.answer(t("no_questions"))
        return
    quiz = {"key": uuid4().hex[:16], "ids": ids, "idx": 0, "marks": [], "answered": False,
            "source": source, "again": again}
    await state.update_data(quiz=quiz)
    await send_current_question(message, state, user, session)


async def send_current_question(
    message: Message, state: FSMContext, user: User, session: AsyncSession
) -> None:
    quiz = (await state.get_data())["quiz"]
    q = await get_question(session, quiz["ids"][quiz["idx"]])
    if q.image_url:
        await send_image(message, session, q.image_url)
    await message.answer(format_question(q, quiz), reply_markup=answer_kb(q.id))


async def send_image(message: Message, session: AsyncSession, url: str) -> None:
    """Savol rasmini yuboradi. Rasm ochilmasa ham test davom etadi."""
    try:
        mid = media_id(url)
        if mid:
            media = await session.get(Media, mid)
            if media:
                await message.answer_photo(BufferedInputFile(media.data, filename=f"rasm{mid}.jpg"))
        else:
            await message.answer_photo(url)
    except Exception as e:  # noqa: BLE001 — noto‘g‘ri havola testni to‘xtatmasin
        log.warning("Savol rasmi yuborilmadi (%s): %s", url, e)


async def close_picker(cb: CallbackQuery) -> None:
    """Tanlash oynasidan ("...:x") boshlansa, o‘sha xabar o‘chadi. Profil va natija xabarlari qoladi."""
    if not cb.data.endswith(":x"):
        return
    try:
        await cb.message.delete()
    except TelegramBadRequest:  # 48 soatdan eski xabarni o‘chirib bo‘lmaydi
        pass


async def show(message: Message, text: str, kb, edit: bool) -> None:
    if not edit:
        await message.answer(text, reply_markup=kb)
        return
    try:
        await message.edit_text(text, reply_markup=kb)
    except TelegramBadRequest:  # o‘zgarmagan yoki juda eski xabar
        pass


# ---------- Orollar ----------

async def show_islands(message: Message, user: User, session: AsyncSession, edit: bool = False) -> None:
    data = islands.overview(await topic_progress(session, user.id), user.island)
    items = [(f"{ICONS[i['art']]} {i['name']} · {i['percent']}%", f"is:{i['key']}")
             for i in data["islands"] if i["topics"]]
    await show(message, t("islands"), list_kb([*items, (t("btn_mixed"), "qm:mixed:x")]), edit)


@router.message(F.text.in_(button("btn_islands")))
async def open_islands(message: Message, user: User, session: AsyncSession, state: FSMContext) -> None:
    await leave_input_state(state)
    await show_islands(message, user, session)


@router.callback_query(F.data.startswith("is:"))
async def on_island(cb: CallbackQuery, user: User, session: AsyncSession) -> None:
    key = cb.data.split(":")[1]
    island = islands.detail(await topic_progress(session, user.id), int(key)) if key.isdigit() else None
    if island is None:
        await show_islands(cb.message, user, session, edit=True)
    else:
        nxt = island["next"] or {"name": "—", "solved": 0, "goal": 0}
        text = t("island", icon=ICONS[island["art"]], name=island["name"], grade=island["grade"],
                 bar=bar(island["percent"]), percent=island["percent"], topics=island["topics"],
                 done=island["topics_done"], next=esc(nxt["name"]), solved=nxt["solved"], goal=nxt["goal"])
        await show(cb.message, text, island_kb(island["key"], bool(island["next"])), edit=True)
    await cb.answer()


@router.callback_query(F.data.startswith("it:"))
async def on_island_topics(cb: CallbackQuery, user: User, session: AsyncSession) -> None:
    _, key, page = cb.data.split(":")
    island = islands.detail(await topic_progress(session, user.id), int(key))
    topics = [x for b in island["books"] for x in b["topics"]] if island else []
    if topics:
        pages = -(-len(topics) // TOPICS_PER_PAGE)
        page = int(page) % pages
        items = [(f"{'✅' if x['done'] else f'{x["solved"]}/{x["goal"]}'} {x['name']}", f"tp:{x['id']}:x")
                 for x in topics[page * TOPICS_PER_PAGE:][:TOPICS_PER_PAGE]]
        text = t("island_topics", icon=ICONS[island["art"]], name=island["name"], page=page + 1, pages=pages)
        await show(cb.message, text, topics_kb(int(key), items, page, pages), edit=True)
    await cb.answer()


@router.callback_query(F.data.startswith(("qm:period", "qm:topic", "per:", "tps:")))
async def on_old_picker(cb: CallbackQuery, user: User, session: AsyncSession) -> None:
    """Eski xabarlardagi tugmalar: orollarga olib boramiz."""
    await show_islands(cb.message, user, session, edit=True)
    await cb.answer()


# ---------- Mashq turlari ----------

@router.message(F.text.in_(button("btn_daily")))
async def open_daily(message: Message, user: User, session: AsyncSession, state: FSMContext) -> None:
    await leave_input_state(state)
    await start_daily(message, state, user, session)


@router.callback_query(F.data == "daily:start")
async def daily_from_button(cb: CallbackQuery, user: User, session: AsyncSession, state: FSMContext) -> None:
    await cb.answer()
    await start_daily(cb.message, state, user, session)


async def start_daily(message: Message, state: FSMContext, user: User, session: AsyncSession) -> None:
    ids = await daily_question_ids(session, user.id)
    if ids:  # shu xabar bilan pastki menyu ham yangilanadi
        await message.answer(t("daily_start", n=len(ids)), reply_markup=main_menu())
    await start_quiz(message, state, user, session, ids, again="daily:start", source="daily")


@router.message(F.text.in_(button("btn_review")))
async def open_review(message: Message, user: User, session: AsyncSession, state: FSMContext) -> None:
    await leave_input_state(state)
    await start_review(message, state, user, session)


@router.callback_query(F.data == "review:start")
async def review_from_button(cb: CallbackQuery, user: User, session: AsyncSession, state: FSMContext) -> None:
    await cb.answer()
    await start_review(cb.message, state, user, session)


async def start_review(message: Message, state: FSMContext, user: User, session: AsyncSession) -> None:
    ids = await due_question_ids(session, user.id, settings.quiz_length)
    if not ids:
        await message.answer(t("review_empty"))
        return
    await message.answer(t("review_start", n=len(ids)))
    await start_quiz(message, state, user, session, ids, again="review:start", source="review")


@router.callback_query(F.data.startswith("qm:mixed"))
async def on_mixed(cb: CallbackQuery, user: User, session: AsyncSession, state: FSMContext) -> None:
    await cb.answer()
    await close_picker(cb)
    ids = await pick_question_ids(session, settings.quiz_length, user_id=user.id)
    await start_quiz(cb.message, state, user, session, ids, again="qm:mixed")


@router.callback_query(F.data.startswith("ig:"))
async def on_island_next(cb: CallbackQuery, user: User, session: AsyncSession, state: FSMContext) -> None:
    """Oroldagi navbatdagi mavzu."""
    key = int(cb.data.split(":")[1])
    topic = islands.next_topic(await topic_progress(session, user.id), key)
    await cb.answer()
    await start_topic(cb.message, state, user, session, topic, again=f"ig:{key}")


@router.callback_query(F.data.startswith("tp:"))
async def on_topic(cb: CallbackQuery, user: User, session: AsyncSession, state: FSMContext) -> None:
    topic_id = int(cb.data.split(":")[1])
    topic = next((x for x in await topic_progress(session, user.id) if x.id == topic_id), None)
    await cb.answer()
    await close_picker(cb)
    await start_topic(cb.message, state, user, session, topic, again=f"tp:{topic_id}")


async def start_topic(message: Message, state: FSMContext, user: User, session: AsyncSession,
                      topic: TopicProgress | None, again: str) -> None:
    ids: list[int] = []
    if topic:
        ids = await pick_question_ids(session, settings.quiz_length, topic_id=topic.id, user_id=user.id)
        user.island = islands.island_of(topic) or user.island
    await start_quiz(message, state, user, session, ids, again=again)


# ---------- Javob berish ----------

@router.callback_query(F.data.startswith("ans:"))
async def on_answer(cb: CallbackQuery, user: User, session: AsyncSession, state: FSMContext) -> None:
    _, qid_str, chosen = cb.data.split(":")
    qid = int(qid_str)
    quiz = (await state.get_data()).get("quiz")

    # Eski xabardagi tugma bosilgan yoki savolga allaqachon javob berilgan bo‘lsa
    if not quiz or quiz["ids"][quiz["idx"]] != qid or quiz["answered"]:
        await cb.answer(t("quiz_expired"), show_alert=True)
        return

    q = await get_question(session, qid)
    result = await record_answer(session, user, q, chosen, source=quiz["source"])
    quiz["answered"] = True
    quiz["marks"].append(result.is_correct)
    await state.update_data(quiz=quiz)

    last = quiz["idx"] + 1 >= len(quiz["ids"])
    text = format_question(q, quiz) + "\n\n" + format_result(q, chosen)
    await cb.message.edit_text(text, reply_markup=after_answer_kb(q.id, last))
    await cb.answer("✅" if result.is_correct else "❌")

    if await actions_today(session, user.id) == settings.daily_question_count:
        await cb.message.answer(t("goal_done", n=settings.daily_question_count, streak=effective_streak(user)))
    if result.referral:  # do‘st yetarli savol yechdi — ikkalasiga bonus
        await notify_activated(cb.bot, session, result.referral)


@router.callback_query(F.data.in_({"nxt", "nxt:c"}))
async def on_next(cb: CallbackQuery, user: User, session: AsyncSession, state: FSMContext) -> None:
    quiz = (await state.get_data()).get("quiz")
    if not quiz:
        await cb.answer(t("quiz_expired"), show_alert=True)
        return
    if not quiz["answered"]:  # joriy savolga hali javob berilmagan
        await cb.answer()
        return

    # Oldingi xabardan "Keyingi" tugmasini olib tashlaymiz ("Xato bor" qoladi)
    try:
        if cb.data == "nxt":
            await cb.message.edit_reply_markup(reply_markup=report_only_kb(quiz["ids"][quiz["idx"]]))
        else:
            await cb.message.edit_reply_markup(reply_markup=None)
    except TelegramBadRequest:
        pass

    quiz["idx"] += 1
    quiz["answered"] = False
    if quiz["idx"] >= len(quiz["ids"]):
        await state.update_data(quiz=None)
        await send_result(cb.message, user, session, quiz)
    else:
        await state.update_data(quiz=quiz)
        await send_current_question(cb.message, state, user, session)
    await cb.answer()


async def send_result(message: Message, user: User, session: AsyncSession, quiz: dict) -> None:
    """Yakuniy natija: XP, olmos, seriya va kunlik sandiq holati."""
    marks = quiz["marks"]
    total, correct = len(marks), sum(marks)
    percent = round(100 * correct / total)
    title = t("done_great" if percent >= 80 else "done_good" if percent >= 50 else "done_ok")
    text = t(
        "quiz_done", title=title, strip=strip(marks, total), correct=correct, total=total, percent=percent,
        xp=sum(xp_for(m) for m in marks), streak=effective_streak(user),
        gems=await gems.practice(session, user.id, correct, f"bot:{quiz['key']}"),
    )
    if correct < total:
        text += t("quiz_done_review_hint")
    extra = []
    daily = await quests.daily_quests(session, user)
    if not daily["chest"]["opened"]:
        if daily["chest"]["ready"]:
            text += t("chest_ready")
            extra = app_row(t("btn_chest"), "sandiq")
        else:
            text += t("chest_left", done=sum(i["done"] >= i["goal"] for i in daily["items"]))
    await message.answer(text, reply_markup=list_kb([(t("btn_again"), quiz["again"])], extra))
