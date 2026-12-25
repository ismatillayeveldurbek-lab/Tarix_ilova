# Tarix — milliy sertifikatga tayyorgarlik 📜

Tarix fanidan milliy sertifikat imtihoniga tayyorlanuvchilar uchun **Telegram bot** va **Mini App**.
Kurs beshta davr oroliga bo‘lingan: qadimgi dunyodan XXI asrgacha. Kunduzi — moviy osmondagi **Orollar**, kechasi — **Tungi xarita**.
Pastki menyu: Bosh, Mashq, O‘yin, Liga. Interfeys o'zbek tilida. Dizayn qoidalari: [docs/dizayn.md](docs/dizayn.md).

| Bosh (kunduzgi) | Bosh (tungi) | Orol | Mashq |
|---|---|---|---|
| ![](docs/screenshots/bosh-kun.png) | ![](docs/screenshots/bosh-tun.png) | ![](docs/screenshots/orol.png) | ![](docs/screenshots/mashq.png) |

| Savol | To‘g‘ri javob | Xato javob | Sandiq |
|---|---|---|---|
| ![](docs/screenshots/savol.png) | ![](docs/screenshots/togri.png) | ![](docs/screenshots/xato.png) | ![](docs/screenshots/sandiq.png) |

| Qaysi biri oldin? | Kartochka | Imtihon | Liga |
|---|---|---|---|
| ![](docs/screenshots/oyin-javob.png) | ![](docs/screenshots/kartochka.png) | ![](docs/screenshots/imtihon.png) | ![](docs/screenshots/liga.png) |

| Admin: statistika | Admin: savollar |
|---|---|
| ![](docs/screenshots/admin.png) | ![](docs/screenshots/admin-savollar.png) |

## Imkoniyatlar

**O'quvchi uchun (bot va Mini App):**
- 🏝 **Orollar**: beshta davr, har orolda darslik mavzulari. Mavzudagi 10 ta savolni to'g'ri yechsangiz, u "o'tilgan" bo'ladi. Aralash test ham bor. Har javobdan keyin izoh va darslik beti chiqadi.
- 🎁 **Kunlik vazifalar va sandiq**: uchta vazifa bajarilsa, sandiqdan 40 olmos va 30 XP chiqadi.
- ⭐ **Daraja va olmos**: XP darajani oshiradi, olmosga seriya himoyasi olinadi.
- 🔥 **Kunlik 10 savol**: avval takrorlash vaqti kelgan savollar, keyin yangilari. Ketma-ket kunlar hisoblanadi, har kuni 19:00 da eslatma keladi.
- 🔁 **Xatolar ustida ishlash** (oraliqli takrorlash): xato savol 1, 2, 4, 7, 15 va 30 kundan keyin qayta beriladi.
- 🎯 **Sinov imtihoni**: taymer bilan o'tadi. Natijada taxminiy ball, daraja va har bir savol tahlili ko'rsatiladi.
- 📈 **Mavzular bo'yicha o'zlashtirish foizi**: har bir mavzu va davr uchun alohida. Aniqligi 70% dan past mavzular "zaif" deb belgilanadi va mashq qilish tavsiya etiladi. Bu bosh sahifada, "O'zlashtirish" sahifasida va bot profilida ko'rinadi.
- 👥 **Referal (taklif) tizimi**: har kimning shaxsiy havolasi bor (`t.me/<bot>?start=ref_...`). Havola orqali kelgan **yangi** do'st 5 ta savol yechsa, taklif qilgan kishiga **+50 XP**, do'stiga **+20 XP** beriladi. Bu XP haftalik reytingga qo'shiladi. Botda "🎁 Do'stlar" tugmasi va `/taklif` buyrug'i bor, Mini App'da alohida sahifa (havolani nusxalash, Telegram orqali ulashish, do'stlar ro'yxati). Miqdorlar `.env` da sozlanadi.
- 🏆 **Haftalik ligalar**: Bronza, Kumush, Oltin, Yoqut. To'g'ri javobga 10 XP, noto'g'ri javobga 1 XP. Hafta oxirida eng yaxshilar keyingi ligaga o'tadi, birinchi uchlik olmos oladi.
- 📅 **Tarixda bugun**: har kuni 09:00 da kanalga va bot foydalanuvchilariga avtomatik post yuboriladi. Botda `/bugun` buyrug'i ham bor.
- 🖼 **Rasmli savollar** (xarita, portret, hujjat). Rasm bosilsa, kattalashadi.
- 🚩 "Savolda xato bor" tugmasi orqali savoldagi xato adminlarga darhol yetkaziladi. Bitta foydalanuvchi kuniga 20 tagacha xabar yubora oladi.

**Admin uchun (veb admin panel):**
- 📊 Statistika: foydalanuvchilar, faollik, aniqlik, davr va qiyinlik bo'yicha savollar soni. **O'quvchilar eng ko'p xato qiladigan mavzular** va referal ko'rsatkichlari (eng faol taklif qiluvchilar) ham ko'rsatiladi.
- ❓ Savollar: qidirish, filtrlash, qo'shish, tahrirlash va o'chirish. Rasm yuklash mumkin.
- 📥 **Excel/CSV import** savollar va "Tarixda bugun" uchun. Shablonlarni paneldan yuklab olasiz.
- 💾 **Excel'ga eksport (zaxira nusxa)** import formatida: yuklab olasiz, tahrirlaysiz va qayta yuklaysiz.
- 📢 **E'lon yuborish**: hammaga yoki faqat faol foydalanuvchilarga.
- 🗂 Davr va mavzular: nomlash va tartiblash.
- 📅 "Tarixda bugun" voqealari: oy bo'yicha ko'rish, qo'shish va tahrirlash.
- ⚠️ Xato xabarlari: savolni shu yerning o'zida tuzatish mumkin.
- 🎯 **Imtihon formati**: savollar soni, ballar, qiyinlik va davr filtrlari, darajalar. Rasmiy spetsifikatsiya chiqqanda kodga tegmasdan shu yerda o'zgartirasiz.

---

## Qanday ishlaydi

```
                 ┌──────────────── bitta server (python -m app.main) ────────────────┐
 Telegram ──────►│  aiogram bot   ─┐                                                 │
                 │  APScheduler   ─┼──► services/ (biznes logika) ──► PostgreSQL/SQLite│
 Mini App ──────►│  FastAPI /api  ─┘                                                 │
 (React)         │  webapp/dist  (Mini App + admin panel fayllari)                   │
                 └───────────────────────────────────────────────────────────────────┘
```

Bot, Mini App API, admin panel va kunlik eslatmalar **bitta jarayonda** ishlaydi, shuning uchun serverga joylash oson.
Mantiq `services/` papkasida bir marta yozilgan, bot ham, Mini App ham undan foydalanadi.

---

## 1. Kompyuterda ishga tushirish

### Kerakli dasturlar
- **Python 3.12+**: https://www.python.org/downloads/ (Windows'da "Add Python to PATH" belgisini qo'ying)
- **Node.js 20+**: https://nodejs.org/ (Mini App'ni yig'ish uchun kerak)
- **Git**: https://git-scm.com/

### Bot tokeni
1. Telegramda **@BotFather** ga `/newbot` yozing va ko'rsatmalarga amal qiling. Oxirida token olasiz.
2. **@userinfobot** ga yozib, o'z Telegram ID raqamingizni bilib oling. Bu raqam sizni admin qiladi.

### O'rnatish
```bash
git clone https://github.com/ismatillayeveldurbek-lab/Tarix_ilova.git
cd Tarix_ilova

# Mini App'ni yig'ish (bir marta, va frontend o'zgarganda)
cd webapp
npm install
npm run build
cd ..

# Python qismi
cd backend
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
```
`backend/.env` faylini oching va `BOT_TOKEN` hamda `ADMIN_IDS` ni yozing. **Tokenni hech qachon kodga yozmang.**

```bash
alembic upgrade head            # jadvallarni yaratadi
python -m scripts.seed          # 20 ta namuna savol (sinash uchun). Faqat imtihon formati kerak bo'lsa: --faqat-format
python -m app.main              # bot + Mini App + admin panel
```
Endi Telegramda botingizga `/start` yozing.

### Mini App va admin panelni brauzerda ko'rish (Telegram'siz)
Telegram Mini App faqat **HTTPS** manzilda ochiladi. Kompyuterda sinash uchun esa "dev rejim" bor:
```bash
# backend/.env ichiga qo'shing (FAQAT kompyuterda!):
DEV_TELEGRAM_ID=sizning_ID_raqamingiz
```
Keyin `python -m app.main` ni ishga tushirib, brauzerda http://localhost:8000 ni oching.
Admin panel http://localhost:8000/#/admin manzilida.

> ⚠️ Serverga joylashda `DEV_TELEGRAM_ID` ni **0** qoldiring. Aks holda har kim admin bo'lib kira oladi.

Frontend'ni o'zgartirayotganda `webapp` papkasida `npm run dev` ni ishga tushiring. U o'zgarishlarni darhol ko'rsatadi: http://localhost:5173.

### Testlar
```bash
cd backend && pytest      # bot oqimi, API, imtihon, import, takrorlash...
```

---

## Faktlar bazasi

Ilovaning poydevori — `data/baza.csv`: 11 ta darslikdan (6–11-sinf) olingan 3 987 ta fakt (sana, shaxs, atama, joy, urush, asar). Har faktda darslik, paragraf va bet bor. Kartochkalar, testlar va o'yinlar shu faktlardan tuziladi (qarang: `CLAUDE.md`, `docs/mezon-tahlili.md`).

```bash
cd backend
python -m scripts.import_facts --dry-run   # faqat tekshiradi, bazaga yozmaydi
python -m scripts.import_facts             # ../data/baza.csv ni import qiladi
```

Import xavfsiz: faktlar ID bo'yicha yangilanadi. `ishonch=past` qatorlar o'quvchiga ko'rsatilmaydi. Har qator `CLAUDE.md` dagi qoidalar bo'yicha tekshiriladi (manba bor-yo'qligi, yil va asr mosligi, qo'sh qo'shtirnoq, o‘/g‘ belgisi va hokazo). Admin panelda **Faktlar bazasi** bo'limi bor: qidiruv, filtrlar, faktni yashirish va CSV'ni panel orqali yangilash. Serverda ilova har ishga tushganda baza avtomatik yangilanadi.

## Kunlik takrorlash (kartochkalar)

Faktlar bazasidan avtomatik kartochkalar tuziladi: **karta → "Javobni ko‘rish" → "Bildim / Bilmadim"**.

| Fakt turi | Savol (old tomoni) | Javob (orqa tomoni) |
|---|---|---|
| Sana, urush | "Bu qachon bo‘lgan?" (nomdagi yil yashiriladi) | sana, g‘olib va natija |
| Shaxs | "Kim haqida gap ketmoqda?" + 3 ta ishora | ism, fakt |
| Atama | "Qaysi atama?" + ta‘rif | atama |
| Asar | "Muallifi kim?" yoki "Qaysi asar?" | muallif / asar nomi |
| Joy | "Qaysi shahar / davlat / hudud?" + tavsif (nom yashiriladi) | joy nomi, hozirgi joyi |
| Sanasi yo‘q faktlar | "Bu haqida nimani bilasiz?" (faol eslash) | darslikdagi fakt |

- Javob serverdan faqat "Javobni ko‘rish" bosilganda keladi. Savol matnida javob "…" bilan yashiriladi; yashirib bo‘lmaydigan karta ko‘rsatilmaydi (3 840 tadan 3 839 tasi ishlatiladi).
- **"Bilmadim"** — karta 10 daqiqadan keyin qaytadi. **"Bildim"** — oraliq oshib boradi: 1 → 4 → 10 → 25 → 60 kun. 25 kunlik oraliqqa chiqqan karta "o‘zlashtirildi" hisoblanadi.
- Navbat: avval vaqti kelgan kartalar, keyin yangilari (darslik tartibida, kuniga 20 ta — server tekshiradi).
- Har kartada manba: "6-sinf Jahon tarixi, 6-§, 31-bet" va darslikdan iqtibos.

## O‘yin: "Qaysi biri oldin?"

60 soniyada 24 juftlik: ikki voqeadan oldin bo‘lganini tanlaysiz. Hamma hisob serverda.

- **Oraliq asta torayadi:** 500+ → 100+ → 30+ → 10+ → 10 yildan kam.
- **Javob doim bir ma’noli:** har voqea vaqt oralig‘i sifatida olinadi ("XV asr" = 1401–1500, "XV asrning 60-yillari" = 1460–1469, "1572, 1577-yillar" = 1572–1577). Juftlik faqat oraliqlari kesishmaydigan voqealardan tuziladi. "Shohmurod davri" kabi noaniq sanalar va nomida yil yozilgan voqealar o‘yinga kirmaydi (1 309 ta voqea yaroqli).
- **Ochko:** to‘g‘ri javob +10; ketma-ket 3 ta — ×2, 6 ta — ×3; xato seriyani nolga tushiradi.
- **Javobdan keyin** ikkala yil, "Oldin / Keyin" va darslik beti ko‘rsatiladi; bu paytda soat to‘xtaydi. Sahifa yopilsa, o‘yin to‘xtagan joyidan davom etadi.
- **XP:** har to‘g‘ri javob 3 XP; bugungi 1–2-raund to‘liq, 3-raund yarim, 4-raunddan XP yo‘q; kuniga ko‘pi bilan 100 XP. XP haftalik reytingga qo‘shiladi.
- **Xato qilingan voqealar** kunlik takrorlashga tushadi.

## Faktlardan test savollari

Ilova `data/baza.csv` dagi faktlardan **~3300 ta 4 variantli test savoli** tuzadi:

| Savol turi | Soni | Misol |
|---|---|---|
| Sana | ~1235 | "Bu qaysi sanaga to‘g‘ri keladi? Valmi jangi" → 1783 / 1787 / **1792** / 1801 |
| Atama | ~900 | ta’rif → atama (atama ta’rifda yashirilgan) |
| Shaxs | ~650 | "Kim men?" + 3 ta ishora (ism yashirilgan) |
| Asar muallifi, joy, urush g‘olibi, asar | ~550 | o‘sha davr va hududdagi variantlar |

- Chalg‘ituvchi variantlar o‘sha tur, davr va hududdan olinadi. Sanalar bir xil shaklda (yil yonida yil, asr yonida asr), to‘g‘ri javobga eng yaqinlaridan olinadi va oraliqlari kesishmaydi.
- Javob savol matnida ko‘rinsa, savol tuzilmaydi (testda tekshiriladi).
- Vaqt so‘raladigan savolda davr va mavzu javobdan oldin yuborilmaydi.
- Izohda doim darslik manbasi bor: "Manba: 7-sinf Jahon tarixi, 14-mavzu, 85-bet".
- Mavzular darslik paragraflaridan olinadi (Kurs dasturi: 4 davr, ~350 mavzu).
- Savollar serverda har ishga tushganda yangilanadi: `python -m scripts.generate_questions`. Admin paneldan faktlar yuklanganda ham avtomatik qayta tuziladi.
- Admin paneldan tahrirlangan savol qayta tuzishda **o‘zgarmaydi**. Fakt yashirilsa, uning savoli ham o‘chadi.

## Mavzu testlari (`data/testlar/`)

ChatGPT bilan darsliklar bo‘yicha tayyorlangan **6311 ta test**: `K07U_testlar.csv` kabi, 6–11-sinfning
11 ta darsligiga bittadan fayl.

- Mavzu nomlari faktlar bazasidagi mavzularga bog‘langan: bitta mavzuda ham faktlardan tuzilgan, ham shu testlar chiqadi.
- `id` ustuni savolning doimiy raqami: savolni tuzatish yoki o‘chirish mumkin, lekin **qolgan qatorlarning `id` sini o‘zgartirmang** —
  o‘quvchilar javoblari shu raqam bilan bog‘langan.
- Yuklash: `python -m scripts.import_tests` (server ishga tushganda avtomatik).

## XP, kunlik seriya va limitlar

| Manba | XP | Kunlik chegara |
|---|---|---|
| Test va imtihon javobi | to‘g‘ri 10, noto‘g‘ri 1 | — |
| Kartochka (bildim yoki bilmadim) | 2 | 60 XP |
| "Qaysi biri oldin?" | to‘g‘ri javob 3 (1–2-raund to‘liq, 3-raund yarim, 4+ yo‘q) | 100 XP |
| Do‘st taklifi | taklif qilganga 50, do‘stga 20 | — |
| Kunlik sandiq | 30 (va 40 olmos) | 1 marta |

- Barcha XP bugungi hisobda manba bo‘yicha saqlanadi (Profil → "Bugun") va haftalik ligaga qo‘shiladi.
- **Kunlik maqsad — 10 ta mashq**: test javobi, kartochka yoki o‘yindagi javob. Uchalasi ham ketma-ket kunlar seriyasini saqlaydi.
- Limitlar va kunlik hisob **Toshkent vaqti bilan 00:00 da** yangilanadi. Kuniga 20 ta yangi kartochka.
- 19:00 dagi eslatma maqsad bajarilmagan bo‘lsa yuboriladi va seriya uzilish xavfini aytadi.

## 2. Savollarni joylash

1. Telegramda botga **/panel** yozing (sizning ID raqamingiz `ADMIN_IDS` da bo'lishi kerak).
2. **"🖥 Brauzerda ochish"** tugmasini bosing. Admin panel kompyuterda ochiladi, havola 12 soat amal qiladi.
3. **Import** bo'limida **Excel shablon** ni yuklab oling va to'ldiring:

| savol | a | b | c | d | togri | izoh | mavzu | davr | qiyinlik | rasm |
|---|---|---|---|---|---|---|---|---|---|---|
| Amir Temur qaysi yilda tug'ilgan? | 1320 | 1336 | 1370 | 1405 | B | 1336-yil 9-aprelda... | Amir Temur va Temuriylar | O'rta asrlar | 1 | |

4. Faylni panelga tashlang. Natija darhol ko'rinadi: nechta savol qo'shildi, nechtasi takroriy chiqdi, qaysi qatorlarda xato bor.

Qoidalar:
- `togri` ustuniga A, B, C yoki D yoziladi.
- `qiyinlik` ustuniga 1, 2, 3 yoki `oson`, `o'rta`, `qiyin` yoziladi.
- `rasm` ixtiyoriy: rasmning `https://` havolasi. Rasmni keyin savolni tahrirlab yuklash ham mumkin.
- Bazada yo'q mavzu yoki davr avtomatik yaratiladi.
- Matni bir xil savol qayta qo'shilmaydi, shuning uchun bitta faylni qayta yuklash xavfsiz.
- "Tarixda bugun" uchun ustunlar: `oy | kun | yil | sarlavha | matn`.

Botga `.xlsx` yoki `.csv` faylni to'g'ridan-to'g'ri yuborsangiz ham import ishlaydi.

**Namuna savollarni o'chirish:** Admin panel → Savollar → savolni bosing → 🗑. Yoki bazani noldan yarating va `python -m scripts.seed --faqat-format` ni ishga tushiring.

---

## 3. Serverga joylash

Bot hozir **Railway**’da ishlaydi: `main` branch o‘zgarsa, server o‘zi yangilanadi. `BOT_TOKEN`, `ADMIN_IDS` va `DATABASE_URL` faqat Railway sozlamalarida (Variables) turadi.

### Muqobil: Render (tekin)

To‘liq qadam-baqadam qo‘llanma: **[docs/render-joylash.md](docs/render-joylash.md)**.

Qisqacha:
- ma’lumotlar bazasi — **Neon** (tekin PostgreSQL);
- ilova — **Render**, `render.yaml` bo‘yicha (**New → Blueprint**);
- tekin server uxlab qolmasligi uchun — **UptimeRobot**, `/api/health` ni 5 daqiqada bir tekshiradi.

`BOT_TOKEN`, `DATABASE_URL`, `ADMIN_IDS` faqat Render sozlamalariga yoziladi. `WEBAPP_URL` Render domenidan avtomatik olinadi.
Ilova har ishga tushganda jadvallarni yangilaydi (`alembic upgrade head`) va faktlar bazasini `data/baza.csv` dan yuklaydi. Namuna savollar yuklanmaydi.
Boshqa xosting (Railway, VPS) uchun ham shu `Dockerfile` ishlaydi. Kompyuterda PostgreSQL bilan sinash uchun: `docker compose up --build`.
Testlarni PostgreSQL'da yurgizish: `TEST_DATABASE_URL=postgresql://... pytest` (ko‘rsatilgan baza tozalanadi).

---

## Loyiha tuzilmasi

```
├── Dockerfile, docker-compose.yml
├── backend/
│   ├── .env.example            # sozlamalar namunasi
│   ├── alembic/                # baza migratsiyalari
│   ├── app/
│   │   ├── main.py             # TO'LIQ ilova: bot + API + eslatmalar
│   │   ├── config.py, db.py, security.py
│   │   ├── models/             # jadvallar
│   │   ├── services/           # mantiq: quiz, review, exam, islands, quests, league, gems, xp, history, importer...
│   │   ├── bot/                # Telegram bot: handlers/, texts.py, scheduler.py
│   │   └── api/                # FastAPI: routes/app_routes.py (Mini App), routes/admin.py
│   ├── data/                   # namuna savollar va voqealar
│   ├── scripts/seed.py
│   └── tests/
└── webapp/                     # Mini App + admin panel (React + TypeScript)
    └── src/
        ├── pages/              # Home (orollar), Island, Lesson, Oldin, Cards, Exam, Rating (liga), Chest, Profile, admin/*
        ├── components/         # kit (karta, tugma, osmon...), Reward (sandiq), QuestionView, Nav, Icons, ui
        ├── assets/3d/          # 3D rasmlar (manbasi: tools/3d, Blender)
        └── lib/                # api, telegram, theme (kun/tun), art, router, store
```

## Kelajak uchun tayyor
- **Premium (Click/Payme):** `users.premium_until` maydoni bor. To'lov webhook'lari `api/routes/` ga yangi fayl sifatida qo'shiladi.
- **AI yordamchi va o'yin rejimlari:** yangi `services/` moduli va yangi sahifa sifatida qo'shiladi.
