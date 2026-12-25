"""Orollar: kurs beshta davr oroliga bo‘lingan, har orol — bitta sinf darsliklari.

* Mavzu "o‘tilgan" — undagi TOPIC_GOAL ta savolning oxirgi javobi to‘g‘ri (savol kam bo‘lsa — hammasi).
* Orol foizi — uning barcha mavzulari bo‘yicha shu maqsadning bajarilgan qismi.
* Mavzuning to‘liq o‘zlashtirish foizi (hamma savollar bo‘yicha) alohida ko‘rsatiladi: services/progress.py.
"""
from dataclasses import dataclass

from app.services.progress import MIN_ATTEMPTS, WEAK_BELOW, TopicProgress

TOPIC_GOAL = 10


@dataclass(frozen=True)
class Island:
    key: int        # sinf (10 — 10–11-sinf)
    name: str
    grade: str
    art: str        # webapp/src/assets/3d/<art>.webp


ISLANDS = [
    Island(6, "Qadimgi dunyo", "6-sinf", "ziggurat"),
    Island(7, "V–XII asrlar", "7-sinf", "fortress"),
    Island(8, "XIII–XV asrlar", "8-sinf", "registon"),
    Island(9, "XVI–XIX asrlar", "9-sinf", "ship"),
    Island(10, "XX–XXI asrlar", "10–11-sinf", "rocket"),
]
KEYS = {i.key for i in ISLANDS}
# Darsligi noma’lum (admin qo‘lda qo‘shgan) mavzular davri bo‘yicha joylanadi
PERIOD_ISLAND = {"Qadimgi davr": 6, "O‘rta asrlar": 7, "Yangi davr": 9, "Eng yangi davr": 10}


def name_of(key: int | None) -> str:
    """Foydalanuvchi turgan orol nomi (hali boshlamagan bo‘lsa — birinchisi)."""
    return next((i.name for i in ISLANDS if i.key == key), ISLANDS[0].name)


def island_of(t: TopicProgress) -> int | None:
    if t.book_key:
        return min(max(t.book_key[0], 6), 10)
    return PERIOD_ISLAND.get(t.period_name or "")


def topic_goal(t: TopicProgress) -> tuple[int, int]:
    """(bajarilgan, maqsad)."""
    goal = min(TOPIC_GOAL, t.total)
    return min(t.mastered, goal), goal


def _is_done(t: TopicProgress) -> bool:
    solved, goal = topic_goal(t)
    return solved >= goal


def _topics(items: list[TopicProgress], key: int) -> list[TopicProgress]:
    # Darslik bo‘yicha (O‘zbekiston, so‘ng Jahon tarixi), ichida — mavzular tartibida
    return sorted((t for t in items if island_of(t) == key), key=lambda t: t.book_key or (0, False))


def next_topic(items: list[TopicProgress], key: int) -> TopicProgress | None:
    """"Davom etish": birinchi o‘tilmagan mavzu, hammasi o‘tilgan bo‘lsa — eng kam o‘zlashtirilgani."""
    topics = _topics(items, key)
    fresh = next((t for t in topics if not _is_done(t)), None)
    return fresh or min(topics, key=lambda t: t.percent, default=None)


def _percent(topics: list[TopicProgress]) -> int:
    pairs = [topic_goal(t) for t in topics]
    solved, goal = sum(p[0] for p in pairs), sum(p[1] for p in pairs)
    if not solved:
        return 0
    return max(1, int(100 * solved / goal))   # 100% — faqat hammasi o‘tilganda


def overview(items: list[TopicProgress], last: int | None = None) -> dict:
    """Bosh sahifa uchun: beshta orol va foydalanuvchi turgan joy."""
    out = []
    for i in ISLANDS:
        topics = _topics(items, i.key)
        nxt = next_topic(items, i.key)
        solved, goal = topic_goal(nxt) if nxt else (0, 0)
        out.append({
            "key": i.key, "name": i.name, "grade": i.grade, "art": i.art, "percent": _percent(topics),
            "topics": len(topics), "topics_done": sum(_is_done(t) for t in topics),
            "next": {"id": nxt.id, "name": nxt.name, "solved": solved, "goal": goal} if nxt else None,
        })
    current = last if last in KEYS else next((o["key"] for o in out if o["topics"] and o["percent"] < 100), ISLANDS[0].key)
    return {"islands": out, "current": current}


def detail(items: list[TopicProgress], key: int) -> dict | None:
    """Orol sahifasi: darsliklar va mavzular."""
    head = next((o for o in overview(items)["islands"] if o["key"] == key), None)
    if head is None:
        return None
    books: dict[str, list[dict]] = {}
    for t in _topics(items, key):
        solved, goal = topic_goal(t)
        books.setdefault(t.book or "Qo‘shimcha mavzular", []).append({
            "id": t.id, "name": t.name, "total": t.total, "solved": solved, "goal": goal,
            "done": solved >= goal, "percent": t.percent, "accuracy": t.accuracy,
            "weak": t.attempts >= MIN_ATTEMPTS and (t.accuracy or 0) < WEAK_BELOW,
        })
    return {**head, "books": [{"title": b, "topics": ts} for b, ts in books.items()]}
