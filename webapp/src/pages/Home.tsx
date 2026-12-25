import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { DailyQuests, TodayExtras } from "../components/DailyPanel";
import { ChevronLeft, ChevronRight } from "../components/Icons";
import { Art, Bar, Btn, Head, Sky, Tile, TopBar, WRAP, cx, fmt, go } from "../components/kit";
import { calm } from "../components/motion";
import { Sheet } from "../components/ui";
import type { ArtName } from "../lib/art";
import { useStore } from "../lib/store";
import { haptic } from "../lib/telegram";
import { useNight } from "../lib/theme";
import type { Home, Island } from "../lib/types";

export function HomePage() {
  const { home } = useStore();
  const night = useNight();
  if (!home) return null;
  return night ? <NightMap home={home} /> : <DayIslands home={home} />;
}

const start = (i: Island) => go(i.next ? `/lesson?mode=next&id=${i.key}` : "/lesson?mode=mixed");

/* ---------- Kunduzgi: orollar aylanmasi ---------- */
let lastSlide: number | null = null; // orol sahifasidan qaytganda o‘sha orol turaversin

function DayIslands({ home }: { home: Home }) {
  const list = home.islands;
  const find = (key: number | null) => Math.max(0, list.findIndex((i) => i.key === key));
  const [at, setAt] = useState(() => find(lastSlide ?? home.current));
  const car = useRef<HTMLDivElement>(null);
  const now = list[at];

  useLayoutEffect(() => {
    const el = car.current;
    if (el) el.scrollLeft = el.clientWidth * at;
  }, []); // faqat ochilganda: keyin foydalanuvchi o‘zi suradi

  // Oyna o‘lchami o‘zgarsa (Telegram kattalashsa, telefon burilsa) o‘sha orol o‘rtada qolsin
  useEffect(() => {
    let w = car.current?.clientWidth ?? 0;
    const fix = () => {
      const el = car.current;
      if (!el || el.clientWidth === w) return;
      w = el.clientWidth;
      el.scrollLeft = w * at;
    };
    window.addEventListener("resize", fix);
    return () => window.removeEventListener("resize", fix);
  }, [at]);

  const move = (d: number) => {
    haptic.select();
    const el = car.current!;
    el.scrollTo({ left: el.clientWidth * Math.max(0, Math.min(list.length - 1, at + d)), behavior: calm() ? "auto" : "smooth" });
  };
  const onScroll = () => {
    const el = car.current!;
    const n = Math.round(el.scrollLeft / el.clientWidth);
    if (n !== at && list[n]) { setAt(n); lastSlide = list[n].key; }
  };
  const arrow = "tile3 press absolute z-[3] grid h-[52px] w-11 place-items-center !rounded-2xl top-[calc(var(--isl)*.5-32px)] disabled:invisible";

  return (
    <div className="relative">
      <Sky />
      <TopBar />
      <div className={cx(WRAP, "relative z-[1]")}>
        <div className="relative">
          <div ref={car} onScroll={onScroll} className="car" aria-roledescription="karusel" aria-label="Davr orollari">
            {list.map((i, n) => (
              <div key={i.key} aria-hidden={n !== at}>
                <Art name={i.art} className="isl" style={n === at ? undefined : { animationPlayState: "paused" }} />
                <div className="shade mb-2.5" />
                <Tile onClick={() => go(`/orol?key=${i.key}`)} className="!w-[calc(100%-32px)] px-4 pb-3.5 pt-3">
                  <span className="mb-2 flex items-end gap-3">
                    <span className="min-w-0 flex-1">
                      <span className="block text-[15px] text-muted">{i.grade}</span>
                      <span className="block text-[22px] font-extrabold leading-tight tracking-[-.2px]">{i.name}</span>
                    </span>
                    <b className="text-[19px] font-extrabold tabular-nums">{i.percent}%</b>
                  </span>
                  <Bar value={i.percent / 100} />
                  <span className="mt-2.5 flex items-center gap-2 text-[15px] leading-snug text-muted">
                    <span className="min-w-0 flex-1 truncate">{i.next ? i.next.name : "Savollar tez orada qo‘shiladi"}</span>
                    {i.next && <b className="shrink-0 font-bold tabular-nums">{i.next.solved}/{i.next.goal}</b>}
                  </span>
                </Tile>
              </div>
            ))}
          </div>
          <button type="button" className={cx(arrow, "left-2.5")} disabled={at === 0} onClick={() => move(-1)} aria-label="Oldingi davr"><ChevronLeft size={24} /></button>
          <button type="button" className={cx(arrow, "right-2.5")} disabled={at === list.length - 1} onClick={() => move(1)} aria-label="Keyingi davr"><ChevronRight size={24} /></button>
        </div>
        <div className="flex justify-center gap-[7px] pb-3 pt-2" aria-hidden>
          {list.map((i, n) => <i key={i.key} className={cx("h-[9px] rounded-[5px] transition-[width] duration-200", n === at ? "w-[26px] bg-white" : "w-[9px] bg-white/55")} />)}
        </div>
        <div className="px-4"><Btn onClick={() => start(now)}>{now.percent > 0 ? "Davom etish" : "Boshlash"}</Btn></div>

        <div className="mt-6 rounded-t-[30px] bg-sheet px-4 pb-[calc(var(--nav)+28px)] pt-5">
          <DailyQuests quests={home.quests} />
          <Head className="mt-8">O‘yinlar</Head>
          <Modes home={home} />
          <TodayExtras home={home} className="mt-8" />
        </div>
      </div>
    </div>
  );
}

/** O‘yin turlari: to‘rtta rangli karta */
export function Modes({ home }: { home: Home }) {
  const cards = home.cards.due + home.cards.new_left;
  const items: [string, ArtName, string, string, string][] = [
    ["/oldin", "glass", "Qaysi biri oldin?", "60 soniya", "orange"],
    ["/cards", "cards", "Kartochkalar", cards ? `${cards} ta tayyor` : "Bugungisi tugadi", "pink"],
    ["/exam", "swords", "Imtihon", home.exam ? `${home.exam.count} savol, ${home.exam.minutes} daqiqa` : "Tez orada", "blue"],
    ["/lesson?mode=review", "target", "Xatolar ustida", home.due_count ? `${fmt(home.due_count)} ta kutmoqda` : "Xato qolmadi", "violet"],
  ];
  return (
    <div className="mt-3.5 grid grid-cols-2 gap-x-3 gap-y-4">
      {items.map(([to, art, title, sub, hue]) => (
        <button key={to} type="button" onClick={() => go(to)}
          className={cx("hue press relative flex h-[156px] flex-col items-start overflow-hidden rounded-3xl p-3.5 text-left", hue)}>
          <span className="text-[18px] font-extrabold leading-[1.15]">{title}</span>
          <span className="mt-1 text-[14px] font-medium leading-tight">{sub}</span>
          <Art name={art} className="absolute -bottom-1 -right-1 h-[86px] w-[86px]" />
        </button>
      ))}
    </div>
  );
}

/* ---------- Tungi: bitta yo‘ldagi xarita ---------- */
const STEP = 288;
const spot = (n: number) => 40 + (4 - n) * STEP;             // orolning tepasi, px (pastdan yuqoriga: qadimgidan yangiga)
const PEAK: Record<Island["art"], number> = { ziggurat: 51, fortress: 18, registon: 39, ship: 26, rocket: 47 }; // rasmda cho‘qqi qayerda
const HEIGHT = spot(0) + 264 + 236;                          // pastida tugmali panel uchun joy
const node = (n: number) => [n % 2 ? 254 : 118, spot(n) + 98];
/** n-oroldan keyingisiga yo‘l bo‘lagi */
const leg = (n: number) => {
  const [x0, y0] = node(n), [x1, y1] = node(n + 1), s = n % 2 ? -1 : 1;
  return `M${x0} ${y0}C${x0 + s * 205} ${y0 - 60} ${x1 + s * 78} ${y1 + 80} ${x1} ${y1}`;
};

function NightMap({ home }: { home: Home }) {
  const [sheet, setSheet] = useState(false);
  const map = useRef<HTMLDivElement>(null);
  const cur = Math.max(0, home.islands.findIndex((i) => i.key === home.current));
  const island = home.islands[cur];
  const { chest } = home.quests;

  useLayoutEffect(() => {
    const top = map.current!.offsetTop + spot(cur);
    window.scrollTo(0, Math.max(0, top - Math.max(118, (window.innerHeight - 440) / 2)));
  }, [cur]);

  return (
    <div className="relative">
      <Sky />
      <div className="sticky top-0 z-10 bg-[linear-gradient(#140f3a_45%,transparent)]"><TopBar /></div>
      <div ref={map} className="relative z-[1] mx-auto w-full max-w-[430px]" style={{ height: HEIGHT }}>
        <svg viewBox={`0 0 372 ${HEIGHT}`} preserveAspectRatio="none" className="absolute inset-0 h-full w-full" aria-hidden>
          <g fill="none" strokeWidth="12" strokeLinecap="round" strokeDasharray="2 24">
            {[0, 1, 2, 3].map((n) => <path key={n} d={leg(n)} stroke={n < cur ? "#ffc71f" : "#fff"} strokeOpacity={n < cur ? 1 : .28} />)}
          </g>
        </svg>
        {home.islands.map((i, n) => (
          <button key={i.key} type="button" onClick={() => go(`/orol?key=${i.key}`)} style={{ top: spot(n) }}
            className={cx("press absolute flex w-[224px] flex-col items-center", n % 2 ? "right-1.5" : "left-1.5")}>
            {n === cur && (
              <span style={{ top: PEAK[i.art] - 44 }} className="absolute z-[2] animate-hop rounded-[14px] bg-gold px-3.5 py-1.5 text-[15px] font-extrabold text-gold-ink after:absolute after:-bottom-2 after:left-1/2 after:-ml-[9px] after:border-[9px] after:border-b-0 after:border-transparent after:border-t-gold">
                Siz shu yerdasiz
              </span>
            )}
            <Art name={i.art} className={cx("w-full", n === cur && "animate-fl")}
              style={n !== cur && i.percent === 0 ? { filter: "saturate(.4) brightness(.66)" } : undefined} />
            <span className="tile3 relative -mt-[22px] !rounded-2xl px-3.5 pb-2.5 pt-2 text-center">
              <b className="block text-[17px] font-extrabold leading-tight">{i.name}</b>
              <span className="text-[15px] text-muted">{i.grade}, {i.percent}%</span>
            </span>
          </button>
        ))}
      </div>

      <div className="fixed inset-x-0 bottom-[var(--nav)] z-[5] px-3 pb-3.5">
        <Tile className="mx-auto max-w-[536px] px-3.5 pb-[18px] pt-3">
          <div className="mb-3 flex items-center gap-3">
            <div className="min-w-0 flex-1">
              <div className="line-clamp-2 text-[19px] font-extrabold leading-[1.18] tracking-[-.2px]">{island.next?.name ?? island.name}</div>
              <div className="mt-0.5 text-[15px] text-muted">{island.next ? `${island.next.goal} ta savoldan ${island.next.solved} tasi yechilgan` : "Savollar tez orada qo‘shiladi"}</div>
            </div>
            <button type="button" onClick={() => { haptic.tap(); setSheet(true); }} aria-label="Kunlik vazifalar va sandiq" className="press relative -my-1 shrink-0">
              <Art name={chest.opened ? "chest_open" : "chest"} size={60} className={chest.ready && !chest.opened ? "animate-wob" : undefined} />
              {!chest.opened && (
                <span className="absolute -bottom-0.5 -right-1 rounded-lg bg-gold px-1.5 text-[13px] font-extrabold tabular-nums text-gold-ink">
                  {home.quests.items.filter((q) => q.done >= q.goal).length}/{home.quests.items.length}
                </span>
              )}
            </button>
          </div>
          <Btn onClick={() => start(island)}>{island.percent > 0 ? "Davom etish" : "Boshlash"}</Btn>
        </Tile>
      </div>

      {sheet && (
        <Sheet onClose={() => setSheet(false)}>
          <DailyQuests quests={home.quests} />
          <TodayExtras home={home} className="mt-8" />
        </Sheet>
      )}
    </div>
  );
}
