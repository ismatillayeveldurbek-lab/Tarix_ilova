"""Botning barcha matnlari shu yerda.

Matnni o‘zgartirmoqchi bo‘lsangiz, faqat shu faylni tahrirlang.
"""
from app.config import settings

TEXTS: dict[str, str] = {
    # Boshlash
    "welcome": (
        "<b>Tarix — milliy sertifikatga tayyorgarlik</b>\n\n"
        "Beshta orol — beshta davr: qadimgi dunyodan bugungi kungacha.\n\n"
        "🏝 {questions} ta savol, har javobda izoh va darslik beti\n"
        "🎁 Har kuni uchta vazifa va sandiq\n"
        "⏳ «Qaysi biri oldin?» o‘yini\n"
        "🏆 Haftalik liga"
    ),
    "menu_hint": "Pastdagi menyu orqali shu yerda, chatda ham mashq qilishingiz mumkin 👇",

    # Menyu tugmalari
    "btn_daily": "🔥 Kunlik {n} savol",
    "btn_islands": "🏝 Orollar",
    "btn_review": "🔁 Xatolar ustida",
    "btn_exam": "🎯 Imtihon",
    "btn_rating": "🏆 Liga",
    "btn_profile": "👤 Profil",
    "btn_invite": "🎁 Do‘stlar",
    "btn_settings": "⚙️ Sozlamalar",
    "btn_app": "📱 Ilovani ochish",
    "btn_share": "📤 Do‘stga yuborish",

    "app_open": "Orollar, o‘yin va sandiq ilovada 👇",

    # Referal
    "invite": (
        "🎁 <b>Do‘stlar bilan o‘ynang</b>\n\n"
        "Do‘stingiz havolangiz orqali kirib, <b>{min} ta savol</b> yechsa:\n"
        "• sizga <b>+{xp_inviter} XP</b>\n"
        "• do‘stingizga <b>+{xp_invited} XP</b>\n\n"
        "Taklif qilingan: <b>{invited}</b>, faol: <b>{active}</b>, topilgan XP: <b>{earned}</b>\n\n"
        "Sizning havolangiz:\n{link}"
    ),
    "share_text": "Tarixdan milliy sertifikatga birga tayyorlanamiz! Orollar, kunlik sandiq va haftalik liga 🏝",
    "ref_joined": (
        "🎉 Do‘stingiz <b>{name}</b> havolangiz orqali qo‘shildi!\n"
        "U {min} ta savol yechgach, sizga <b>+{xp} XP</b> beriladi."
    ),
    "ref_activated": "🎁 <b>{name}</b> {min} ta savol yechdi. Sizga <b>+{xp} XP</b> qo‘shildi!",
    "ref_welcome": "👋 Sizni do‘stingiz <b>{name}</b> taklif qildi! {min} ta savol yeching va <b>+{xp} XP</b> oling.",
    "ref_bonus": "🎁 Taklif bonusi: <b>+{xp} XP</b>! Haftalik ligaga qo‘shildi.",

    # Orollar va mavzular
    "islands": "🏝 <b>Orollar</b>\n\nHar orolda bitta davr. Qaysi biridan boshlaymiz?",
    "island": (
        "{icon} <b>{name}</b> ({grade})\n"
        "{bar} {percent}%\n"
        "{topics} mavzudan {done} tasi o‘tildi\n\n"
        "Navbatdagi mavzu: <b>{next}</b> ({solved}/{goal})"
    ),
    "island_topics": "{icon} <b>{name}</b>: mavzular ({page}/{pages})\n✅ o‘tilgan, raqam — yechilgan savollar",
    "btn_mixed": "🎲 Barcha orollardan aralash",
    "btn_go": "▶️ Davom etish",
    "btn_topics": "📚 Mavzular",
    "btn_back": "⬅️ Orqaga",
    "no_questions": "😕 Bu bo‘limda hozircha savol yo‘q.",

    # Test
    "question_header": "<b>Savol {n}/{total}</b>  {strip}",
    "correct": "✅ <b>To‘g‘ri!</b>",
    "wrong": "❌ <b>Noto‘g‘ri.</b> To‘g‘ri javob: <b>{letter}) {answer}</b>",
    "your_answer": "Sizning javobingiz: {letter}",
    "explanation": "💡 <b>Izoh:</b> {text}",
    "source": "📖 <i>{text}</i>",
    "btn_next": "Keyingi savol ➡️",
    "btn_finish": "Natijani ko‘rish 🏁",
    "btn_report": "🚩 Savolda xato bor",
    "quiz_expired": "Bu test yakunlangan yoki eskirgan. Menyudan yangisini boshlang",
    "quiz_done": (
        "{title}\n\n"
        "{strip}\n"
        "🎯 <b>{correct}/{total}</b> to‘g‘ri ({percent}%)\n"
        "⚡️ <b>+{xp} XP</b>\n"
        "💎 <b>+{gems}</b> olmos\n"
        "🔥 Seriya: <b>{streak}</b> kun"
    ),
    "done_great": "🏆 <b>Zo‘r natija!</b>",
    "done_good": "👏 <b>Yaxshi natija!</b>",
    "done_ok": "🏁 <b>Mashq tugadi</b>",
    "quiz_done_review_hint": "\n\nXatolar takrorlashga tushdi: \"🔁 Xatolar ustida\".",
    "chest_ready": "\n\n🎁 <b>Kunlik sandiq tayyor!</b> Uni ilovada oching.",
    "chest_left": "\n\n🎁 Kunlik vazifalar: {done}/3",
    "btn_chest": "🎁 Sandiqni ochish",
    "btn_again": "▶️ Yana mashq",
    "goal_done": "🎉 <b>Kunlik maqsad bajarildi!</b> Bugun {n} ta mashq. 🔥 Seriya: <b>{streak}</b> kun",

    # Kunlik mashq va takrorlash
    "daily_start": "🔥 <b>Kunlik mashq</b>: {n} ta savol. Avval takrorlash vaqti kelganlari, keyin yangilari.",
    "review_start": "🔁 <b>Xatolar ustida ishlash</b>: {n} ta savol.",
    "review_empty": (
        "🎉 Hozircha takrorlash kerak bo‘lgan savol yo‘q.\n\n"
        "Xato javob bergan savollaringiz shu yerga tushadi va 1, 2, 4, 7, 15, 30 kundan keyin "
        "qayta beriladi."
    ),
    "reminder": (
        "🔥 <b>{streak} kunlik seriyangiz sizni kutmoqda!</b>\n"
        "Bugun yana <b>{n} ta mashq</b> qilsangiz, uzilmaydi. Test, kartochka yoki o‘yin — farqi yo‘q."
    ),
    "reminder_new": (
        "🏝 <b>{island}</b> oroli sizni kutmoqda!\n"
        "Bugun <b>{n} ta mashq</b> bajaring va yangi seriyani boshlang 🔥"
    ),
    "btn_start_daily": "▶️ Boshlash",

    # Imtihon
    "exam_open": (
        "🎯 <b>{name}</b>\n\n"
        "Savollar: <b>{count}</b> ta\nVaqt: <b>{minutes}</b> daqiqa\n\n"
        "Imtihon ilovada, vaqtga qarab topshiriladi 👇"
    ),
    "btn_open_exam": "🎯 Imtihonni boshlash",
    "exam_not_configured": "Imtihon formati hali sozlanmagan.",
    "webapp_missing": "📱 Ilova (Mini App) hali sozlanmagan. Admin WEBAPP_URL ni kiritishi kerak.",

    # Liga
    "league_title": "🏆 <b>{name} liga</b>",
    "league_up": "Birinchi {promote} o‘rin {next} ligaga o‘tadi, kamida {min_xp} XP kerak.",
    "league_top": "Eng yuqori liga. O‘rningizni saqlang!",
    "league_ends": "Hafta tugashiga {left} qoldi.",
    "league_line": "⬆️ <i>{next} ligaga o‘tish chegarasi</i>",
    "league_empty": "Bu hafta ligangizda hali hech kim mashq qilmadi. Birinchi bo‘ling! 💪",
    "league_you_none": "Siz bu hafta hali XP yig‘madingiz. Bitta test yetarli!",
    "btn_league_app": "🏆 Ligani ilovada ochish",

    # Tarixda bugun
    "history_none": "📅 Bugungi sana uchun voqea kiritilmagan.",

    # Xato xabari
    "report_ask": "Savoldagi xatoni qisqacha yozing (masalan: \"to‘g‘ri javob B emas, C\").\nBekor qilish: /bekor",
    "report_thanks": "🙏 Rahmat! Xabaringiz adminlarga yuborildi.",
    "report_cancelled": "Bekor qilindi.",
    "report_limit": "Bugun juda ko‘p xabar yubordingiz. Ertaga urinib ko‘ring.",
    "btn_continue": "Davom etish ➡️",

    # Sozlamalar
    "settings": (
        "⚙️ <b>Sozlamalar</b>\n\n"
        "Kunlik eslatma: <b>{reminder}</b>\n"
        "Vaqtini va ko‘rinishni (kunduzgi, tungi) ilovadagi profilda o‘zgartirasiz."
    ),
    "on": "yoqilgan ({time})",
    "off": "o‘chirilgan",
    "btn_toggle_reminder": "🔔 Eslatmani yoqish/o‘chirish",
    "btn_open_profile": "📱 Profilni ilovada ochish",

    # Profil
    "profile": (
        "👤 <b>{name}</b>\n\n"
        "⭐️ <b>{level}-daraja</b>, keyingisiga {left} XP\n"
        "{bar}\n\n"
        "🔥 Seriya: <b>{streak}</b> kun (rekord: {best})\n"
        "🛡 Seriya himoyasi: <b>{freezes}</b>\n"
        "💎 Olmos: <b>{gems}</b>\n"
        "🏆 {league} liga: {place}\n\n"
        "📊 Jami javoblar: <b>{total}</b>, aniqlik {percent}%\n"
        "🏝 O‘zlashtirish: <b>{mastery}%</b>\n"
        "🔁 Takrorlash kutayotgan savollar: <b>{due}</b>"
    ),
    "profile_place": "<b>{rank}-o‘rin</b>, haftada {xp} XP",
    "profile_no_place": "bu hafta hali XP yo‘q",
    "weak_title": "\n\n🎯 <b>Zaif mavzular</b>, mashq qilish uchun bosing:",
    "new_topic_hint": "\n\n💡 Tavsiya: <b>{name}</b> mavzusini boshlang.",
}

# Telegram eski menyu tugmalarini foydalanuvchi /start bosguncha saqlab turadi: ular ham ishlasin
OLD_BUTTONS: dict[str, tuple[str, ...]] = {
    "btn_islands": ("📝 Test ishlash",),
    "btn_review": ("🔁 Xatolar ustida ishlash",),
    "btn_exam": ("🎯 Sinov imtihoni",),
    "btn_rating": ("🏆 Reyting",),
    "btn_invite": ("👥 Do‘stlarni taklif qilish",),
}


def button(key: str) -> set[str]:
    """Menyu tugmasining matnlari (hozirgisi va eskilari)."""
    text = t(key, n=settings.daily_question_count) if key == "btn_daily" else t(key)
    return {text, *OLD_BUTTONS.get(key, ())}


def t(key: str, **kwargs) -> str:
    """Matnni oladi va {o‘zgaruvchilarni} qo‘yadi."""
    return TEXTS[key].format(**kwargs) if kwargs else TEXTS[key]
