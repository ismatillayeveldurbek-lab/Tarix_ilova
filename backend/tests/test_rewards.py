"""Orollar, daraja, olmos, kunlik vazifalar va sandiq, seriya himoyasi, haftalik liga."""
from datetime import timedelta

import pytest
from sqlalchemy import func, select

from app.db import SessionLocal, local_today, utcnow
from app.models import Answer, GameSession, GemEntry, LeagueResult, LeagueWeek, Question, User
from app.services import gems, islands, league, quests, streak, xp
from app.services.facts import get_daily_stat
from app.services.progress import TopicProgress, topic_progress
from app.services.quiz import pick_question_ids, record_answer, split_source
from app.services.rating import monday_of, user_rank, week_start_utc
from app.services.users import get_or_create_user
from tests.test_api import client, init_data
from tests.test_services import load_sample


def topic(id, mastered, total=30, book=(8, False), **kw):
    return TopicProgress(id, f"Mavzu {id}", 1, "O‘rta asrlar", total, mastered=mastered, answered=mastered,
                         book=f"{book[0]}-sinf" if book else None, book_key=book or (), **kw)


def test_level_grows_with_xp():
    assert [xp.level_info(n)["level"] for n in (0, 99, 100, 299, 300, 1000)] == [1, 1, 2, 2, 3, 5]
    assert xp.level_info(200) == {"level": 2, "xp": 200, "left": 100, "percent": 50}


def test_island_progress_and_next_topic():
    items = [topic(1, 30), topic(2, 4), topic(3, 0, total=6), topic(4, 0, book=(11, True))]
    o = islands.overview(items)
    eight = next(i for i in o["islands"] if i["key"] == 8)
    # maqsad: har mavzuda 10 ta (savol kam bo'lsa — hammasi): (10 + 4 + 0) / (10 + 10 + 6)
    assert eight["percent"] == 53 and (eight["topics_done"], eight["topics"]) == (1, 3)
    assert eight["next"] == {"id": 2, "name": "Mavzu 2", "solved": 4, "goal": 10}
    assert next(i for i in o["islands"] if i["key"] == 10)["topics"] == 1   # 10 va 11-sinf bitta orol
    assert o["current"] == 8 and islands.overview(items, last=10)["current"] == 10
    # hammasi o'tilgan bo'lsa — eng kam o'zlashtirilgan mavzu
    assert islands.next_topic([topic(1, 30), topic(2, 12)], 8).id == 2
    # darsligi yo'q mavzu davri bo'yicha joylanadi
    assert islands.island_of(topic(5, 0, book=None)) == 7
    assert islands.detail(items, 5) is None


def test_split_source():
    assert split_source("Izoh.\n\nManba: 8-sinf Jahon tarixi, 63-bet") == ("Izoh.", "8-sinf Jahon tarixi, 63-bet")
    assert split_source("Oddiy izoh") == ("Oddiy izoh", "")


def test_freeze_keeps_streak():
    d = local_today()
    u = User(streak_current=5, streak_best=5, last_active_date=d - timedelta(days=2), freezes=1)
    assert streak.effective_streak(u, d) == 5
    assert streak.touch_streak(u, d) and u.streak_current == 6 and u.freezes == 0
    u.last_active_date = d - timedelta(days=2)      # himoya tugagan
    assert streak.effective_streak(u, d) == 0
    streak.touch_streak(u, d)
    assert u.streak_current == 1
    # himoya ikki kunga yetmaydi — seriya uziladi, himoya behuda sarflanmaydi
    u.streak_current, u.freezes, u.last_active_date = 9, 1, d - timedelta(days=3)
    streak.touch_streak(u, d)
    assert u.streak_current == 1 and u.freezes == 1


async def test_gems_once_per_key_with_cap(session):
    u = await get_or_create_user(session, 1, "A")
    assert await gems.practice(session, u.id, 30, "dars:1") == 30
    assert await gems.practice(session, u.id, 30, "dars:1") == 30      # takror so'rov — yangi yozuv yo'q
    assert await gems.practice(session, u.id, 30, "dars:2") == 20      # kunlik chegara 50
    assert await gems.practice(session, u.id, 30, "dars:3") == 0
    assert await gems.balance(session, u.id) == 50
    with pytest.raises(gems.GemError):
        await gems.buy_freeze(session, u)
    await gems.earn(session, u.id, 200, "liga", "x")
    await gems.buy_freeze(session, u)
    await gems.buy_freeze(session, u)
    assert u.freezes == 2 and await gems.balance(session, u.id) == 50
    with pytest.raises(gems.GemError):
        await gems.buy_freeze(session, u)


async def test_unsolved_questions_first(session):
    await load_sample(session)
    u = await get_or_create_user(session, 1, "A")
    solved = (await pick_question_ids(session, 6))
    for qid in solved:
        q = await session.get(Question, qid)
        await record_answer(session, u, q, q.correct_option)
    total = await session.scalar(select(func.count()).select_from(Question).where(Question.is_active.is_(True)))
    ids = await pick_question_ids(session, total - 6, user_id=u.id)
    assert not set(ids) & set(solved)


async def test_quests_and_chest(session):
    await load_sample(session)
    u = await get_or_create_user(session, 1, "A")
    q = await session.scalar(select(Question))
    for _ in range(10):
        await record_answer(session, u, q, q.correct_option)
    stat = await get_daily_stat(session, u.id, create=True)
    stat.cards_reviewed = 15
    d = await quests.daily_quests(session, u)
    assert [(i["key"], i["done"]) for i in d["items"]] == [("savol", 10), ("oyin", 0), ("karta", 12)]
    assert not d["chest"]["ready"]
    with pytest.raises(quests.QuestError):
        await quests.open_chest(session, u)
    session.add(GameSession(user_id=u.id, game="oldin", state={"best_combo": 6}))
    await session.flush()
    before = await xp.total_xp(session, u.id)
    assert await quests.open_chest(session, u) == {"gems": 40, "xp": 30}
    assert await xp.total_xp(session, u.id) == before + 30
    assert (await quests.daily_quests(session, u))["chest"]["opened"]
    with pytest.raises(quests.QuestError):
        await quests.open_chest(session, u)


async def _play(session, user: User, monday, correct: int):
    q = await session.scalar(select(Question))
    at = week_start_utc(monday) + timedelta(days=1)
    session.add_all(Answer(user_id=user.id, question_id=q.id, chosen_option="a", is_correct=True, answered_at=at)
                    for _ in range(correct))
    await session.flush()


async def test_league_week_settles_once(session):
    await load_sample(session)
    monday = monday_of(local_today())
    prev = monday - timedelta(days=7)
    users = [await get_or_create_user(session, 100 + i, f"U{i}") for i in range(6)]
    assert await league.settle(session) == 0        # birinchi ishga tushish: hech kim ko'chmaydi
    await session.execute(LeagueWeek.__table__.delete())
    session.add(LeagueWeek(week_start=prev - timedelta(days=7)))
    for u, n in zip(users, (30, 25, 20, 15, 5)):    # 300, 250, 200, 150, 50 XP
        await _play(session, u, prev, n)
    users[5].league = 2                             # Oltin ligada, lekin mashq qilmagan
    await session.flush()

    assert await league.settle(session) == 4
    for u in users:
        await session.refresh(u)
    assert [u.league for u in users] == [1, 1, 1, 0, 0, 1]
    assert [await gems.balance(session, u.id) for u in users] == [60, 40, 20, 0, 0, 0]
    assert await league.settle(session) == 0        # ikkinchi marta hisoblanmaydi
    assert await session.scalar(select(func.count()).select_from(LeagueResult)) == 6

    v = await league.view(session, users[0])
    assert v["league"]["name"] == "Kumush" and v["last"]["moved"] == 1 and v["last"]["rank"] == 1
    await league.mark_seen(session, users[0])
    assert (await league.view(session, users[0]))["last"] is None

    await _play(session, users[1], monday, 3)       # yangi hafta: jadval faqat o'z ligasidan
    await _play(session, users[3], monday, 9)
    assert await user_rank(session, users[1].id, users[1].league) == 1
    assert [r["name"] for r in (await league.view(session, users[0]))["rows"]] == ["U1"]


async def test_small_scores_do_not_promote(session):
    await load_sample(session)
    prev = monday_of(local_today()) - timedelta(days=7)
    session.add(LeagueWeek(week_start=prev - timedelta(days=7)))
    u = await get_or_create_user(session, 1, "A")
    await _play(session, u, prev, 5)                # 50 XP < 100
    assert await league.settle(session) == 0 and u.league == 0


async def test_api_rewards_flow(seeded):
    async with client("tma " + init_data(500)) as c:
        home = (await c.get("/api/home")).json()
        assert len(home["islands"]) == 5 and home["user"]["level"]["level"] == 1 and home["user"]["gems"] == 0
        assert home["league"] == {"tier": 0, "name": "Bronza"} and len(home["quests"]["items"]) == 3
        key = next(i["key"] for i in home["islands"] if i["topics"])
        page = (await c.get(f"/api/islands/{key}")).json()
        assert page["books"][0]["topics"]
        assert (await c.get("/api/islands/99")).status_code == 404

        lesson = (await c.post("/api/lessons", json={"mode": "next", "id": key})).json()
        assert lesson["questions"]
        assert (await c.post(f"/api/lessons/{lesson['lesson_id']}/finish")).status_code == 409   # hali tugamagan
        correct = 0
        for q in lesson["questions"]:
            r = (await c.post("/api/answers", json={
                "lesson_id": lesson["lesson_id"], "question_id": q["id"], "option": "a"})).json()
            assert "source" in r and "Manba:" not in r["explanation"]
            correct += r["is_correct"]
        done = (await c.post(f"/api/lessons/{lesson['lesson_id']}/finish")).json()
        assert done["correct"] == correct and done["gems"] == correct == done["gems_total"]
        again = (await c.post(f"/api/lessons/{lesson['lesson_id']}/finish")).json()
        assert again["gems_total"] == correct        # takror so'rov olmosni ko'paytirmaydi

        home = (await c.get("/api/home")).json()
        assert home["current"] == key
        assert (await c.post("/api/chest")).status_code == 409
        assert (await c.post("/api/freeze")).status_code == 409
        r = (await c.get("/api/rating")).json()
        assert r["league"]["name"] == "Bronza" and r["rows"][0]["is_me"] and r["ends_at"].endswith("Z")
        assert (await c.post("/api/rating/seen")).json() == {"ok": True}
        # boshqa odamning darsi
    async with client("tma " + init_data(501)) as c:
        assert (await c.post(f"/api/lessons/{lesson['lesson_id']}/finish")).status_code == 404
    async with SessionLocal() as s:
        assert await s.scalar(select(func.count()).select_from(GemEntry)) == (1 if correct else 0)
        assert utcnow() and await topic_progress(s, 1)
