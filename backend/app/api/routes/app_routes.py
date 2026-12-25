"""Mini App uchun API (foydalanuvchi tomoni)."""
from datetime import UTC, time, timedelta
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.deps import CurrentUser, Session
from app.config import settings
from app.db import local_today, utcnow
from app.models import Answer, DailyStat, ExamConfig, ExamSession, LessonSession, Question, User
from app.services import exam as exam_service
from app.services import gems, islands, league, quests, srs, xp
from app.services.daily import daily_question_ids
from app.services.xp import actions_today
from app.services.history import events_for
from app.services.quiz import (
    REPORTS_PER_DAY, create_report, get_question, pick_question_ids, record_answer, reports_last_day, split_source,
)
from app.services import reminder_times
from app.services.progress import group_by_period, overall_percent, recommendation, topic_progress, weak_topics
from app.services.referrals import ensure_ref_code, referral_link, referral_stats
from app.services.rating import user_rank, user_week_xp, xp_for
from app.services.review import due_count, due_question_ids
from app.services.stats import answer_totals
from app.services.streak import effective_streak

router = APIRouter(prefix="/api")
Option = Literal["a", "b", "c", "d"]


def iso(dt) -> str:
    return dt.replace(tzinfo=UTC).isoformat().replace("+00:00", "Z")


def question_out(q: Question, chosen: str | None = None) -> dict:
    data = {
        "id": q.id,
        "text": q.text,
        "options": [{"key": k, "text": v} for k, v in q.options.items()],
        # Vaqt so'raladigan savolda davr/mavzu javobni aytib qo'yadi (CLAUDE.md) — yuborilmaydi
        "period": q.period.name if q.period and not q.asks_time else None,
        "topic": q.topic.name if q.topic and not q.asks_time else None,
        "difficulty": q.difficulty,
        "image": q.image_url,
    }
    if chosen is not None:
        data["chosen"] = chosen
    return data


# ---------- Bosh sahifa va profil ----------

async def week_activity(session, user: User) -> list[dict]:
    """Oxirgi 7 kun: qaysi kunlari faol bo‘lgan (ketma-ketlik kalendari uchun)."""
    today = local_today()
    since = utcnow() - timedelta(days=8)
    times = await session.scalars(
        select(Answer.answered_at).where(Answer.user_id == user.id, Answer.answered_at >= since)
    )
    active = {t.replace(tzinfo=UTC).astimezone(settings.tz).date() for t in times}
    active |= set(await session.scalars(  # kartochka va o‘yin kunlari ham
        select(DailyStat.day).where(DailyStat.user_id == user.id, DailyStat.actions > 0,
                                    DailyStat.day >= today - timedelta(days=7))))
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    return [{"date": d.isoformat(), "weekday": d.weekday(), "active": d in active} for d in days]


@router.get("/home")
async def home(user: CurrentUser, session: Session) -> dict:
    await league.ensure_settled()
    await session.refresh(user)  # hafta yakunida liga o‘zgargan bo‘lishi mumkin
    total, correct = await answer_totals(session, user.id)
    progress = await topic_progress(session, user.id)
    config = await exam_service.get_active_config(session)
    events = await events_for(session)
    return {
        "user": {
            "name": user.full_name, "is_admin": user.is_admin,
            "streak": effective_streak(user), "streak_best": user.streak_best,
            "reminder_enabled": user.reminder_enabled,
            "reminder_time": user.reminder_time.strftime("%H:%M"),
            "level": xp.level_info(await xp.total_xp(session, user.id)),
            "gems": await gems.balance(session, user.id),
            "freezes": user.freezes, "freeze_max": gems.FREEZE_MAX, "freeze_cost": gems.FREEZE_COST,
        },
        "today": {"done": await actions_today(session, user.id), "goal": settings.daily_question_count},
        "week": {"xp": await user_week_xp(session, user.id), "rank": await user_rank(session, user.id, user.league),
                 "days": await week_activity(session, user)},
        "totals": {"answers": total, "correct": correct},
        "league": {"tier": user.league, "name": league.LEAGUES[user.league]},
        "due_count": await due_count(session, user.id),
        "cards": {k: v for k, v in (await srs.summary(session, user)).items() if k in ("due", "new_left")},
        "quests": await quests.daily_quests(session, user),
        **islands.overview(progress, user.island),
        "exam": {
            "name": config.name, "count": await exam_service.expected_questions(session, config),
            "minutes": config.duration_minutes,
        } if config else None,
        "recommendation": recommendation(progress),
        "mastery": overall_percent(progress),
        "history_today": [
            {"year": e.year, "title": e.title, "text": e.text} for e in events
        ],
    }


class MeUpdate(BaseModel):
    reminder_enabled: bool | None = None
    reminder_time: str | None = Field(None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")


@router.patch("/me")
async def update_me(body: MeUpdate, user: CurrentUser, session: Session) -> dict:
    if body.reminder_enabled is not None:
        user.reminder_enabled = body.reminder_enabled
    if body.reminder_time:
        h, m = map(int, body.reminder_time.split(":"))
        user.reminder_time = time(h, m)
        user.last_reminder_date = None
    reminder_times.note(user.reminder_time)
    await session.commit()
    return {"ok": True}


# ---------- Orollar, sandiq, himoya ----------

@router.get("/islands/{key}")
async def island(key: int, user: CurrentUser, session: Session) -> dict:
    data = islands.detail(await topic_progress(session, user.id), key)
    if data is None:
        raise HTTPException(404, "Orol topilmadi")
    return data


async def _commit_once(session) -> None:
    """Bir mukofot uchun ikki so‘rov bir vaqtda kelsa, ikkinchisi rad etiladi (gem_entries.key — yagona)."""
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, "Mukofot allaqachon berilgan") from None


@router.post("/chest")
async def chest(user: CurrentUser, session: Session) -> dict:
    """Kunlik sandiq: uchala vazifa bajarilgan bo‘lsa, kuniga bir marta."""
    try:
        got = await quests.open_chest(session, user)
    except quests.QuestError as e:
        raise HTTPException(409, str(e)) from None
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, "Mukofot allaqachon berilgan") from None
    await _commit_once(session)
    return {**got, "gems_total": await gems.balance(session, user.id)}


@router.post("/freeze")
async def buy_freeze(user: CurrentUser, session: Session) -> dict:
    try:
        await gems.buy_freeze(session, user)
    except gems.GemError as e:
        raise HTTPException(409, str(e)) from None
    await session.commit()
    return {"freezes": user.freezes, "gems_total": await gems.balance(session, user.id)}


# ---------- Referal ----------

async def _bot_username(request: Request) -> str:
    bot = getattr(request.app.state, "bot", None)
    if bot is not None:
        from app.bot.referral import bot_username
        return await bot_username(bot)
    return settings.bot_username.lstrip("@")


@router.get("/referrals")
async def referrals(user: CurrentUser, session: Session, request: Request) -> dict:
    code = await ensure_ref_code(session, user)
    stats = await referral_stats(session, user)
    await session.commit()
    return {
        "link": referral_link(await _bot_username(request), code),
        "min_answers": settings.referral_min_answers,
        "xp_inviter": settings.referral_xp_inviter,
        "xp_invited": settings.referral_xp_invited,
        **stats,
    }


# ---------- O‘zlashtirish ----------

@router.get("/progress")
async def progress_view(user: CurrentUser, session: Session) -> dict:
    items = await topic_progress(session, user.id)
    return {
        "overall": overall_percent(items),
        "mastered": sum(i.mastered for i in items),
        "total": sum(i.total for i in items),
        "periods": group_by_period(items),
        "weak": [i.as_dict() for i in weak_topics(items)],
        "recommendation": recommendation(items),
    }


# ---------- Darslar (mashq) ----------

class LessonIn(BaseModel):
    mode: Literal["mixed", "period", "topic", "daily", "review", "next"]
    id: int | None = None   # topic/period — id; next — orol (sinf)


@router.post("/lessons")
async def start_lesson(body: LessonIn, user: CurrentUser, session: Session) -> dict:
    n = settings.quiz_length
    if body.mode == "daily":
        ids = await daily_question_ids(session, user.id)
    elif body.mode == "review":
        ids = await due_question_ids(session, user.id, n)
    elif body.mode == "period":
        ids = await pick_question_ids(session, n, period_id=body.id, user_id=user.id)
    elif body.mode in ("topic", "next"):
        progress = await topic_progress(session, user.id)
        if body.mode == "next":  # orolda navbatdagi mavzu
            topic = islands.next_topic(progress, body.id or 0)
        else:
            topic = next((t for t in progress if t.id == body.id), None)
        ids = await pick_question_ids(session, n, topic_id=topic.id, user_id=user.id) if topic else []
        if topic and (key := islands.island_of(topic)):
            user.island = key
    else:
        ids = await pick_question_ids(session, n, user_id=user.id)
    questions = [q for q in [await get_question(session, i) for i in ids] if q]
    source = body.mode if body.mode in ("daily", "review") else "practice"
    lesson = LessonSession(user_id=user.id, source=source, question_ids=[q.id for q in questions])
    session.add(lesson)
    await session.commit()
    return {"lesson_id": lesson.id, "source": source,
            "questions": [question_out(q) for q in questions]}


LESSON_TTL = timedelta(hours=24)


class AnswerIn(BaseModel):
    lesson_id: int
    question_id: int
    option: Option


@router.post("/answers")
async def answer(body: AnswerIn, user: CurrentUser, session: Session, request: Request) -> dict:
    lesson = await session.get(LessonSession, body.lesson_id)
    if lesson is None or lesson.user_id != user.id or utcnow() - lesson.created_at > LESSON_TTL:
        raise HTTPException(404, "Dars topilmadi yoki eskirgan. Yangi dars boshlang")
    if body.question_id not in lesson.question_ids:
        raise HTTPException(400, "Bu savol ushbu darsda yo‘q")
    if body.question_id in lesson.answered_ids:
        raise HTTPException(409, "Bu savolga allaqachon javob berilgan")
    q = await get_question(session, body.question_id)
    if q is None:
        raise HTTPException(404, "Savol topilmadi")
    lesson.answered_ids = [*lesson.answered_ids, q.id]  # yangi ro‘yxat — SQLAlchemy o‘zgarishni ko‘radi
    result = await record_answer(session, user, q, body.option, source=lesson.source)
    lesson.correct_count += int(result.is_correct)
    referral = result.referral
    done = await actions_today(session, user.id)
    await session.commit()
    goal = settings.daily_question_count
    bot = getattr(request.app.state, "bot", None)
    if referral and bot is not None:  # do‘st yetarli savol yechdi — taklif qilganga xabar
        from app.bot.referral import notify_activated
        await notify_activated(bot, session, referral)
    text, source = split_source(q.explanation)
    return {
        "is_correct": result.is_correct,
        "correct_option": q.correct_option,
        "explanation": text, "source": source,
        "xp": xp_for(result.is_correct),
        "referral_bonus": settings.referral_xp_invited if referral else 0,
        "streak": user.streak_current,
        "streak_increased": result.streak_increased,
        "today_done": done, "goal": goal, "goal_reached": done == goal,
    }


@router.post("/lessons/{lesson_id}/finish")
async def finish_lesson(lesson_id: int, user: CurrentUser, session: Session) -> dict:
    """Dars yakuni: har to‘g‘ri javobga bitta olmos (kunlik chegara bilan). Takror so‘rov xavfsiz."""
    lesson = await session.get(LessonSession, lesson_id)
    if lesson is None or lesson.user_id != user.id:
        raise HTTPException(404, "Dars topilmadi")
    total, correct = len(lesson.question_ids), lesson.correct_count
    if len(lesson.answered_ids) < total:
        raise HTTPException(409, "Dars hali tugamagan")
    got = await gems.practice(session, user.id, correct, f"dars:{lesson.id}")
    await _commit_once(session)
    return {
        "correct": correct, "total": total, "xp": correct * xp_for(True) + (total - correct) * xp_for(False),
        "gems": got, "gems_total": await gems.balance(session, user.id),
        "streak": effective_streak(user), "quests": await quests.daily_quests(session, user),
    }


class ReportIn(BaseModel):
    question_id: int
    comment: str = Field(min_length=1, max_length=2000)


@router.post("/reports")
async def report(body: ReportIn, user: CurrentUser, session: Session, request: Request) -> dict:
    if await reports_last_day(session, user.id) >= REPORTS_PER_DAY:
        raise HTTPException(429, "Bugun juda ko‘p xabar yubordingiz. Ertaga urinib ko‘ring")
    q = await get_question(session, body.question_id)
    if q is None:
        raise HTTPException(404, "Savol topilmadi")
    rep = await create_report(session, user, q.id, body.comment)
    await session.commit()
    bot = getattr(request.app.state, "bot", None)
    if bot is not None:
        from app.bot.handlers.report import notify_admins
        await notify_admins(bot, rep, q, user)
    return {"ok": True}


# ---------- Reyting ----------

@router.get("/rating")
async def rating(user: CurrentUser, session: Session) -> dict:
    """Haftalik liga: foydalanuvchi o‘z ligasidagilar bilan bellashadi."""
    await league.ensure_settled()
    await session.refresh(user)
    return {**await league.view(session, user), "ends_at": iso(league.ends_at())}


@router.post("/rating/seen")
async def rating_seen(user: CurrentUser, session: Session) -> dict:
    """O‘tgan hafta yakuni ko‘rsatildi."""
    await league.mark_seen(session, user)
    await session.commit()
    return {"ok": True}


# ---------- Imtihon ----------

async def _exam_payload(session, exam: ExamSession, user: User) -> dict:
    config = await session.get(ExamConfig, exam.config_id)
    items = await exam_service.exam_items(session, exam)
    questions = [question_out(await get_question(session, i.question_id), i.chosen_option or "")
                 for i in items]
    return {
        "id": exam.id, "name": config.name if config else "",
        "deadline": iso(exam.deadline_at), "now": iso(utcnow()), "questions": questions,
    }


@router.get("/exam")
async def exam_info(user: CurrentUser, session: Session) -> dict:
    config = await exam_service.get_active_config(session)
    open_exam = await exam_service.get_open_exam(session, user)
    await session.commit()
    past = await session.scalars(
        select(ExamSession).where(ExamSession.user_id == user.id, ExamSession.finished_at.is_not(None))
        .order_by(ExamSession.id.desc()).limit(10)
    )
    max_score = float(config.scoring.get("max_score", 0)) if config else 0
    return {
        "config": {
            "name": config.name, "count": await exam_service.expected_questions(session, config),
            "minutes": config.duration_minutes, "max_score": max_score,
            "grades": config.grades,
        } if config else None,
        "open_exam_id": open_exam.id if open_exam else None,
        "history": [{"id": e.id, "date": iso(e.finished_at), "score": e.score, "grade": e.grade} for e in past],
    }


@router.post("/exam/start")
async def exam_start(user: CurrentUser, session: Session) -> dict:
    try:
        exam = await exam_service.start_exam(session, user)
    except exam_service.ExamError as e:
        raise HTTPException(400, str(e)) from None
    await session.commit()
    return await _exam_payload(session, exam, user)


async def _get_own_exam(session, exam_id: int, user: User) -> ExamSession:
    exam = await session.get(ExamSession, exam_id)
    if exam is None or exam.user_id != user.id:
        raise HTTPException(404, "Imtihon topilmadi")
    return exam


class ExamAnswerIn(BaseModel):
    question_id: int
    option: Option


@router.put("/exam/{exam_id}/answer")
async def exam_answer(exam_id: int, body: ExamAnswerIn, user: CurrentUser, session: Session) -> dict:
    exam = await _get_own_exam(session, exam_id, user)
    try:
        await exam_service.save_answer(session, exam, body.question_id, body.option)
    except exam_service.ExamError as e:
        raise HTTPException(409, str(e)) from None
    await session.commit()
    return {"ok": True}


@router.post("/exam/{exam_id}/finish")
async def exam_finish(exam_id: int, user: CurrentUser, session: Session) -> dict:
    exam = await _get_own_exam(session, exam_id, user)
    result = await exam_service.finish_exam(session, exam, user)
    got = await gems.practice(session, user.id, result.correct // 2, f"imtihon:{exam.id}")
    await _commit_once(session)
    items = []
    for i in result.items:
        q = await get_question(session, i.question_id)
        items.append({
            **question_out(q, i.chosen_option or ""),
            "correct_option": q.correct_option, "is_correct": bool(i.is_correct),
            **dict(zip(("explanation", "source"), split_source(q.explanation))), "points": i.points,
        })
    return {
        "score": result.score, "max_score": result.max_score, "percent": result.percent,
        "grade": result.grade, "correct": result.correct, "total": result.total, "gems": got, "items": items,
    }
