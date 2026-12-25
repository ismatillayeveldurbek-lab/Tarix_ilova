"""Test: savollarni tanlash va javobni qayd etish."""
from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import utcnow
from app.models import Answer, Period, Question, QuestionReport, Referral, Topic, User
from app.services.referrals import try_activate
from app.services.review import update_review
from app.services.rating import xp_for
from app.services.xp import award, count_actions


async def pick_question_ids(
    session: AsyncSession,
    count: int,
    topic_id: int | None = None,
    period_id: int | None = None,
    user_id: int | None = None,
) -> list[int]:
    """Tasodifiy tartibda faol savollar ID’lari. user_id berilsa — avval shu foydalanuvchi hali
    to‘g‘ri yechmagan savollar, ular tugasa — qolganlari."""
    q = select(Question.id).where(Question.is_active.is_(True))
    if topic_id:
        q = q.where(Question.topic_id == topic_id)
    if period_id:
        q = q.where(Question.period_id == period_id)
    order = [func.random()]
    if user_id:
        solved = select(Answer.question_id).where(Answer.user_id == user_id, Answer.is_correct.is_(True))
        order.insert(0, Question.id.in_(solved))
    rows = await session.scalars(q.order_by(*order).limit(count))
    return list(rows)


def split_source(explanation: str) -> tuple[str, str]:
    """Izoh matni va darslik manbasi alohida: "...\\n\\nManba: 8-sinf ..., 63-bet"."""
    text, _, source = (explanation or "").rpartition("\n\nManba: ")
    return (text, source.strip()) if source and text else (explanation or "", "")


async def get_question(session: AsyncSession, question_id: int) -> Question | None:
    return await session.get(Question, question_id)


@dataclass
class AnswerResult:
    is_correct: bool
    streak_increased: bool
    referral: Referral | None = None  # shu javob bilan taklif faollashgan bo‘lsa


async def record_answer(
    session: AsyncSession, user: User, question: Question, chosen: str, source: str = "practice"
) -> AnswerResult:
    is_correct = chosen == question.correct_option
    session.add(
        Answer(
            user_id=user.id, question_id=question.id, chosen_option=chosen,
            is_correct=is_correct, source=source,
        )
    )
    await update_review(session, user.id, question.id, is_correct)
    streak_up = await count_actions(session, user)
    await award(session, user.id, xp_for(is_correct), "test")
    await session.flush()
    referral = await try_activate(session, user)
    return AnswerResult(is_correct=is_correct, streak_increased=streak_up, referral=referral)


async def list_periods(session: AsyncSession) -> list[Period]:
    return list(await session.scalars(select(Period).order_by(Period.sort_order, Period.id)))


async def list_topics(session: AsyncSession, period_id: int | None = None) -> list[Topic]:
    q = select(Topic).order_by(Topic.sort_order, Topic.id)
    if period_id:
        q = q.where(Topic.period_id == period_id)
    return list(await session.scalars(q))


REPORTS_PER_DAY = 20  # bitta foydalanuvchi bir kunda yuborishi mumkin bo‘lgan xato xabarlari


async def reports_last_day(session: AsyncSession, user_id: int) -> int:
    return await session.scalar(
        select(func.count()).select_from(QuestionReport).where(
            QuestionReport.user_id == user_id, QuestionReport.created_at >= utcnow() - timedelta(days=1))
    ) or 0


async def create_report(
    session: AsyncSession, user: User, question_id: int, comment: str
) -> QuestionReport:
    report = QuestionReport(user_id=user.id, question_id=question_id, comment=comment[:2000])
    session.add(report)
    await session.flush()
    return report
