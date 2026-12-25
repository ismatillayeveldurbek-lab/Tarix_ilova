"""Botni Telegramga ulanmasdan sinash: so‘rovlar soxta sessiyaga yoziladi."""
import itertools
from datetime import datetime

from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.methods import AnswerCallbackQuery, EditMessageText, GetMe, SendMessage, SendPhoto, TelegramMethod
from aiogram.types import CallbackQuery, Chat, InlineKeyboardMarkup, Message, Update, User as TgUser
from sqlalchemy import func, select

from app.bot.main import create_dispatcher
from app.db import SessionLocal
from app.models import Answer, QuestionReport, ReviewItem
from tests.test_services import load_sample

CHAT = Chat(id=100, type="private")
TG_USER = TgUser(id=100, is_bot=False, first_name="Ali")
_ids = itertools.count(1)


class FakeSession(BaseSession):
    def __init__(self):
        super().__init__()
        self.requests: list[TelegramMethod] = []

    async def make_request(self, bot, method, timeout=None):
        self.requests.append(method)
        if isinstance(method, GetMe):
            return TgUser(id=42, is_bot=True, first_name="Tarix", username="tarix_test_bot")
        if isinstance(method, (SendMessage, EditMessageText)):
            markup = getattr(method, "reply_markup", None)
            return Message(message_id=next(_ids), date=datetime.now(), chat=CHAT, text=method.text,
                           reply_markup=markup if isinstance(markup, InlineKeyboardMarkup) else None)
        return True

    async def close(self):
        pass

    async def stream_content(self, *a, **kw):
        yield b""

    def texts(self):
        return [r.text for r in self.requests if isinstance(r, (SendMessage, EditMessageText))]

    def captions(self):
        return [r.caption for r in self.requests if isinstance(r, SendPhoto)]

    def last_markup(self):
        for r in reversed(self.requests):
            if isinstance(r, (SendMessage, EditMessageText)) and r.reply_markup is not None:
                return r.reply_markup


def msg(text: str, user: TgUser = TG_USER) -> Update:
    chat = Chat(id=user.id, type="private")  # har foydalanuvchi o‘z chatida
    return Update(update_id=next(_ids), message=Message(
        message_id=next(_ids), date=datetime.now(), chat=chat, from_user=user, text=text))


def cb(data: str, user: TgUser = TG_USER) -> Update:
    m = Message(message_id=next(_ids), date=datetime.now(), chat=Chat(id=user.id, type="private"), text="x")
    return Update(update_id=next(_ids), callback_query=CallbackQuery(
        id=str(next(_ids)), from_user=user, chat_instance="ci", message=m, data=data))


DP = create_dispatcher()


async def setup():
    async with SessionLocal() as s:
        await load_sample(s)
        await s.commit()
    fake = FakeSession()
    bot = Bot("42:TEST", session=fake)
    DP.storage.storage.clear()  # har test toza FSM holatidan boshlansin
    return bot, fake, DP


async def test_full_quiz_flow():
    bot, fake, dp = await setup()

    await dp.feed_update(bot, msg("/start"))
    assert "Tarix — milliy sertifikatga tayyorgarlik" in fake.captions()[-1]   # rasmli salom
    assert "menyu" in fake.texts()[-1]

    await dp.feed_update(bot, msg("🏝 Orollar"))
    assert "Orollar" in fake.texts()[-1]
    await dp.feed_update(bot, cb("qm:mixed:x"))
    correct_count = 0
    for i in range(10):
        q_markup = fake.last_markup()
        qid = int(q_markup.inline_keyboard[0][0].callback_data.split(":")[1])
        assert f"Savol {i + 1}/10" in fake.texts()[-1]
        # juft savollarga xato, toq savollarga to‘g‘ri javob beramiz
        from app.models import Question
        async with SessionLocal() as s:
            q = await s.get(Question, qid)
        choice = q.correct_option if i % 2 else next(o for o in "abcd" if o != q.correct_option)
        correct_count += i % 2
        await dp.feed_update(bot, cb(f"ans:{qid}:{choice}"))
        edited = [r.text for r in fake.requests if isinstance(r, EditMessageText)][-1]
        assert ("To‘g‘ri" in edited) or ("Noto‘g‘ri" in edited)
        assert "Izoh" in edited
        # A/B/C/D harflari lotinda qolishi kerak
        assert "<b>A)</b>" in edited

        # ikkinchi marta bosish qabul qilinmaydi
        await dp.feed_update(bot, cb(f"ans:{qid}:a"))
        assert isinstance(fake.requests[-1], AnswerCallbackQuery) and fake.requests[-1].show_alert

        await dp.feed_update(bot, cb("nxt"))

    assert "5/10" in fake.texts()[-1] and "50%" in fake.texts()[-1]
    assert "+55 XP" in fake.texts()[-1]  # 5×10 + 5×1
    assert "+5</b> olmos" in fake.texts()[-1] and "🟥🟩" in fake.texts()[-1]
    assert "Kunlik vazifalar: 1/3" in fake.texts()[-1]   # 10 ta savol bajarildi
    assert fake.last_markup().inline_keyboard[0][0].callback_data == "qm:mixed"   # yana mashq
    assert any("Kunlik maqsad bajarildi" in x for x in fake.texts())
    async with SessionLocal() as s:
        assert await s.scalar(select(func.count()).select_from(Answer)) == 10
        assert await s.scalar(select(func.count()).select_from(ReviewItem)) == 5


async def test_report_flow_and_admin_view():
    bot, fake, dp = await setup()
    await dp.feed_update(bot, msg("/start"))
    await dp.feed_update(bot, msg("📝 Test ishlash"))
    await dp.feed_update(bot, cb("qm:mixed"))
    qid = int(fake.last_markup().inline_keyboard[0][0].callback_data.split(":")[1])
    await dp.feed_update(bot, cb(f"ans:{qid}:a"))

    await dp.feed_update(bot, cb(f"rep:{qid}"))
    assert "xatoni qisqacha yozing" in fake.texts()[-1]
    await dp.feed_update(bot, msg("Javob noto‘g‘ri ko‘rsatilgan"))
    assert "Rahmat" in fake.texts()[-2] or "Rahmat" in fake.texts()[-1]
    # adminga (id 999) xabar ketgan
    assert any(isinstance(r, SendMessage) and r.chat_id == 999 for r in fake.requests)

    async with SessionLocal() as s:
        report = await s.scalar(select(QuestionReport))
        assert report.comment == "Javob noto‘g‘ri ko‘rsatilgan" and report.status == "new"

    # oddiy foydalanuvchi /admin ishlata olmaydi
    n = len(fake.requests)
    await dp.feed_update(bot, msg("/admin"))
    assert len(fake.requests) == n

    admin = TgUser(id=999, is_bot=False, first_name="Admin")
    await dp.feed_update(bot, msg("/reports", admin))
    assert "Javob noto‘g‘ri ko‘rsatilgan" in fake.texts()[-1]
    await dp.feed_update(bot, cb(f"rs:fixed:{report.id}", admin))
    async with SessionLocal() as s:
        assert (await s.get(QuestionReport, report.id)).status == "fixed"


async def test_settings_and_profile():
    bot, fake, dp = await setup()
    await dp.feed_update(bot, msg("/start"))
    await dp.feed_update(bot, msg("⚙️ Sozlamalar"))
    assert "19:00" in fake.texts()[-1]
    await dp.feed_update(bot, cb("set:reminder"))
    assert "o‘chirilgan" in fake.texts()[-1]
    await dp.feed_update(bot, msg("👤 Profil"))
    assert "Jami javoblar" in fake.texts()[-1] and "1-daraja" in fake.texts()[-1]
    assert "Bronza liga" in fake.texts()[-1]


async def test_review_daily_rating_history():
    bot, fake, dp = await setup()
    await dp.feed_update(bot, msg("/start"))

    await dp.feed_update(bot, msg("🔁 Xatolar ustida ishlash"))
    assert "takrorlash kerak bo‘lgan savol yo‘q" in fake.texts()[-1]

    await dp.feed_update(bot, msg("🔥 Kunlik 10 savol"))
    assert "Kunlik mashq" in fake.texts()[-2] and "Savol 1/10" in fake.texts()[-1]
    qid = int(fake.last_markup().inline_keyboard[0][0].callback_data.split(":")[1])
    from app.models import Question
    async with SessionLocal() as s:
        q = await s.get(Question, qid)
    wrong = next(o for o in "abcd" if o != q.correct_option)
    await dp.feed_update(bot, cb(f"ans:{qid}:{wrong}"))

    # xato savol takrorlashga tushdi; vaqtini o‘tkazib yuboramiz
    from datetime import timedelta
    from app.db import utcnow
    async with SessionLocal() as s:
        item = await s.scalar(select(ReviewItem))
        item.next_review_at = utcnow() - timedelta(minutes=1)
        await s.commit()
    await dp.feed_update(bot, msg("🔁 Xatolar ustida ishlash"))
    assert "1 ta savol" in fake.texts()[-2]

    await dp.feed_update(bot, msg("🏆 Reyting"))
    assert "Bronza liga" in fake.texts()[-1] and "1 XP" in fake.texts()[-1]

    await dp.feed_update(bot, msg("/bugun"))
    assert "Tarixda bugun" in fake.texts()[-1] or "voqea kiritilmagan" in fake.texts()[-1]


async def test_scheduler_reminder_and_history(monkeypatch):
    from datetime import date, datetime
    from app.bot import scheduler
    from app.config import settings
    from app.models import HistoryEvent

    bot, fake, dp = await setup()
    await dp.feed_update(bot, msg("/start"))
    async with SessionLocal() as s:
        s.add(HistoryEvent(month=4, day=9, year=1336, title="Amir Temur tavalludi", text="..."))
        await s.commit()

    now = datetime(2026, 4, 9, 19, 0, tzinfo=settings.tz)
    assert await scheduler.send_reminders(bot, now) == 1
    assert "sizni kutmoqda" in fake.texts()[-1]
    assert await scheduler.send_reminders(bot, now) == 0  # shu kuni qayta yuborilmaydi

    monkeypatch.setattr(scheduler, "local_today", lambda: date(2026, 4, 9))
    monkeypatch.setattr(settings, "channel_id", "@test_kanal")
    assert await scheduler.post_history_today(bot) == 1
    assert any(isinstance(r, SendMessage) and r.chat_id == "@test_kanal" for r in fake.requests)
    assert "Amir Temur" in fake.texts()[-1]
    assert await scheduler.post_history_today(bot) == 0  # ikki marta yuborilmaydi


async def test_bot_sends_question_image():
    from app.models import Media, Question
    bot, fake, dp = await setup()
    async with SessionLocal() as s:
        m = Media(mime="image/png", data=b"\x89PNG\r\n\x1a\nxx")
        s.add(m)
        await s.flush()
        for q in (await s.scalars(select(Question))):
            q.image_url = f"/api/media/{m.id}"
        await s.commit()
    await dp.feed_update(bot, msg("/start"))
    await dp.feed_update(bot, msg("📝 Test ishlash"))
    await dp.feed_update(bot, cb("qm:mixed"))
    assert any(isinstance(r, SendPhoto) for r in fake.requests)
    assert "Savol 1/10" in fake.texts()[-1]  # rasmdan keyin savol ham keldi


async def test_profile_shows_weak_topics():
    from datetime import timedelta
    from app.db import utcnow
    from app.models import Answer, Question, User
    bot, fake, dp = await setup()
    await dp.feed_update(bot, msg("/start"))
    async with SessionLocal() as s:
        user = await s.scalar(select(User).where(User.telegram_id == 100))
        q = await s.scalar(select(Question).order_by(Question.id))
        for i in range(3):
            s.add(Answer(user_id=user.id, question_id=q.id, chosen_option="a", is_correct=False,
                         answered_at=utcnow() - timedelta(minutes=i)))
        await s.commit()
    await dp.feed_update(bot, msg("👤 Profil"))
    sent = [r for r in fake.requests if isinstance(r, SendMessage)][-1]
    assert "Zaif mavzular" in sent.text and "O‘zlashtirish" in sent.text.replace("o‘zlashtirish", "O‘zlashtirish")
    button = sent.reply_markup.inline_keyboard[0][0]
    assert button.callback_data.startswith("tp:") and "0%" in button.text
    await dp.feed_update(bot, cb(button.callback_data))  # tugma mavzu testini boshlaydi
    assert "Savol 1/" in fake.texts()[-1]


async def test_islands_and_topic_pages():
    from app.models import Question, Topic, User
    from app.services import islands

    bot, fake, dp = await setup()
    async with SessionLocal() as s:   # bitta orolda juda ko‘p mavzu bo‘lsa ham ro‘yxat sig‘sin
        q = await s.scalar(select(Question).where(Question.topic_id.is_not(None)))
        period_id = q.period_id
        for i in range(120):
            topic = Topic(name=f"Mavzu {i:03}", period_id=period_id, sort_order=i)
            s.add(topic)
            await s.flush()
            s.add(Question(text=f"Savol {i}?", option_a="a", option_b="b", option_c="c", option_d="d",
                           correct_option="a", topic_id=topic.id, period_id=period_id))
        await s.commit()
    await dp.feed_update(bot, msg("/start"))
    await dp.feed_update(bot, msg("📝 Test ishlash"))   # eski menyu tugmasi ham ishlaydi
    keys = [b[0].callback_data for b in fake.last_markup().inline_keyboard]
    assert keys[-1] == "qm:mixed:x" and all(k.startswith("is:") for k in keys[:-1])

    big = None
    for k in keys[:-1]:
        await dp.feed_update(bot, cb(k))
        assert "o‘tildi" in fake.texts()[-1]
        await dp.feed_update(bot, cb(f"it:{k[3:]}:0"))
        rows = fake.last_markup().inline_keyboard
        assert sum(len(x) for x in rows) <= 11
        if len(rows[-2]) == 2:
            big = k[3:]
    assert big, "sahifalangan orol bo‘lishi kerak"

    seen, page = set(), 0
    while True:
        await dp.feed_update(bot, cb(f"it:{big}:{page}"))
        topics = {b[0].callback_data for b in fake.last_markup().inline_keyboard if b[0].callback_data.startswith("tp:")}
        if topics <= seen:
            break   # aylanib, birinchi sahifaga qaytdi
        seen |= topics
        page += 1
    assert len(seen) >= 120

    await dp.feed_update(bot, cb(sorted(seen)[0]))
    assert "Savol 1/" in fake.texts()[-1]
    async with SessionLocal() as s:
        user = await s.scalar(select(User).where(User.telegram_id == 100))
        assert user.island == int(big)
    assert islands.name_of(None) == "Qadimgi dunyo"


async def test_app_opens_from_inline_button(monkeypatch):
    """Pastki menyudan ochilgan ilovaga Telegram foydalanuvchini tanitmaydi: tugma xabar ostida bo‘lsin."""
    from aiogram.types import ReplyKeyboardMarkup
    from app.config import settings
    monkeypatch.setattr(settings, "webapp_url", "https://ilova.test")
    bot, fake, dp = await setup()
    await dp.feed_update(bot, msg("/start"))
    photo = next(r for r in fake.requests if isinstance(r, SendPhoto))
    assert photo.reply_markup.inline_keyboard[0][0].web_app.url == "https://ilova.test/"
    menu = next(r.reply_markup for r in fake.requests
                if isinstance(r, SendMessage) and isinstance(r.reply_markup, ReplyKeyboardMarkup))
    assert all(b.web_app is None for row in menu.keyboard for b in row)
    await dp.feed_update(bot, msg("📱 Ilovani ochish"))
    assert fake.last_markup().inline_keyboard[0][0].web_app.url == "https://ilova.test/"
    await dp.feed_update(bot, msg("🏆 Liga"))
    assert fake.last_markup().inline_keyboard[0][0].web_app.url == "https://ilova.test/#/rating"


def test_league_text_marks_border_and_me():
    from datetime import timedelta
    from app.bot.handlers.menu import league_text, time_left
    data = {
        "league": {"name": "Kumush", "next": "Oltin", "promote": 3, "min_xp": 100},
        "rows": [{"rank": i, "name": f"<U{i}>", "xp": 1300 - i, "is_me": False} for i in range(1, 13)],
        "me": {"rank": 12, "xp": 1288},
    }
    text = league_text(data, time_left(timedelta(days=2, hours=13, minutes=5)))
    lines = text.split("\n")
    assert "2 kun 13 soat" in text and "&lt;U1&gt;" in text
    border = next(i for i, x in enumerate(lines) if "chegarasi" in x)
    assert lines[border - 1].startswith("🥉") and lines[border + 1].startswith("4.")
    assert lines[-1].startswith("12.") and "Siz" in lines[-1]
    assert time_left(timedelta(minutes=5)) == "1 soatdan kam"
