# Dizayn tizimi: Orollar va Tungi xarita

Ilova o‘yinga o‘xshaydi: kurs beshta davr oroliga bo‘lingan, o‘quvchi orolma-orol sayohat qiladi.

| Rejim | Ko‘rinish | Bosh sahifa |
|---|---|---|
| **Kunduzgi — Orollar** | moviy osmon, oq bo‘rtma kartalar | orollar chapga-o‘ngga suriladi |
| **Tungi — Tungi xarita** | binafsha tun, yulduzlar | orollar bitta yo‘lda, pastdan yuqoriga |

Rejim Telegram mavzusiga ergashadi; profilda «Telegram / Kunduzgi / Tungi» tanlanadi (`webapp/src/lib/theme.ts`).

## Qoidalar
1. **Bitta asosiy tugma.** Har ekranda bitta sariq tugma — keyingi qadam. Qolganlari oq.
2. **Hamma narsa bosiladi.** Bosiladigan element pastki "qalinligi" (soya) bilan turadi va bosilganda cho‘kadi (`.press`).
3. **3D rasmlar mazmun beradi**, bezak emas: sandiq — mukofot, qumsoat — vaqt, kubok — liga. Bir buyum hamma joyda bir ma’noda.
4. **Rang ma’nosi:** sariq — asosiy amal va bajarilgan yo‘l; yashil — to‘g‘ri; qizil — xato; ko‘k — tanlangan.
   Rang yolg‘iz qolmaydi: yonida belgi (✓, ✕) yoki matn bor.
5. **Matn qisqa, katta.** Eng kichik matn 13 px, savol 20–25 px. Bosiladigan joy kamida 44 px.
6. **Harakat ozroq, sababi bor:** sandiq ochilishi, o‘rin ko‘tarilishi, XP sanalishi. `prefers-reduced-motion` yoqilsa, to‘xtaydi.
7. **Javob oldindan ko‘rinmaydi.** Vaqt savolida mavzu, sinf va davr javobdan keyin chiqadi.

## Fayllar
| Nima | Qayerda |
|---|---|
| Ranglar (kun/tun) | `webapp/src/styles.css` boshidagi `:root` va `[data-theme="dark"]` |
| Tugma, karta, osmon, orol, harakatlar | `webapp/src/index.css` (`.btn3`, `.tile3`, `.sky3`, `.isl`, `.opt3`, `.fb3`) |
| Tayyor bo‘laklar | `webapp/src/components/kit.tsx` (Tile, Btn, Bar, Row, Page, Sky...) |
| Mukofot ekrani (sandiq) | `webapp/src/components/Reward.tsx` |
| 3D rasmlar | `webapp/src/assets/3d/*.webp`, manbasi `tools/3d/` (Blender) |
| Shrift | Rubik, ilovaning o‘zida (`@fontsource-variable/rubik`); tashqi serverga so‘rov yo‘q |
| Bot matnlari | `backend/app/bot/texts.py`; salom rasmi `backend/app/bot/media/salom.jpg` |

Yangi ekran qilishda avval `kit.tsx` dagi tayyor bo‘laklarni ishlating, joylashuv uchun — Tailwind.
Ranglarni `text-ink`, `text-muted`, `bg-panel` kabi nomlar bilan yozing: tungi rejim o‘zi moslashadi.

## Mukofotlar (hammasi serverda hisoblanadi)
- **Daraja** — jami XP bo‘yicha: 2-daraja 100, 3 — 300, 4 — 600 XP... (`services/xp.py`)
- **Olmos** — testdagi har to‘g‘ri javobga 1, o‘yin va imtihonda har 2 tasiga 1 (kuniga 50 tagacha), sandiqdan 40, ligadan 60/40/20. 100 olmosga seriya himoyasi olinadi (`services/gems.py`).
- **Kunlik vazifalar** — 10 ta savol, o‘yinda 5 ta ketma-ket, 12 ta kartochka. Uchalasi bajarilsa, sandiq ochiladi (`services/quests.py`).
- **Ligalar** — Bronza, Kumush, Oltin, Yoqut. Har dushanba yakun: birinchi 3 o‘rin (yoki 20%) ko‘tariladi, kamida 100 XP kerak; bir hafta mashq qilmagan bir pog‘ona tushadi (`services/league.py`).

## Ilhom manbalari
Orolma-orol sayohat g‘oyasi — Monopoly Go; sandiq va haftalik liga — Duolingo. Rasmlar, ranglar, matn va joylashuv o‘zimizniki.
