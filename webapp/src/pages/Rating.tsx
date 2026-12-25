import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Art, Btn, Initials, Page, Sky, Tile, WRAP, cx, fmt, go } from "../components/kit";
import { Confetti, calm } from "../components/motion";
import { Reward } from "../components/Reward";
import { Loading } from "../components/ui";
import { api } from "../lib/api";
import { cupOf } from "../lib/art";
import { useStore } from "../lib/store";
import type { Rating } from "../lib/types";
import { useApi } from "../lib/useApi";

const RANK_KEY = "tarix_liga";
const MEDAL = ["", "bg-[#ffc71f] text-[#4a2b00]", "bg-[#c9d3e4] text-[#26334d]", "bg-[#e39a63] text-[#4a2408]"];

function endsIn(iso: string): string {
  const ms = Math.max(0, new Date(iso).getTime() - Date.now());
  const d = Math.floor(ms / 86_400_000), h = Math.floor((ms % 86_400_000) / 3_600_000);
  return d ? `${d} kun ${h} soat` : h ? `${h} soat` : `${Math.max(1, Math.floor(ms / 60_000))} daqiqa`;
}

/** Oxirgi ko‘rilgan o‘rin: undan ko‘tarilgan bo‘lsa, qator yuqoriga chiqib boradi */
function takeSeenRank(key: string, rank: number | null): number | null {
  try {
    const old = JSON.parse(localStorage.getItem(RANK_KEY) ?? "null") as { key: string; rank: number } | null;
    if (rank) localStorage.setItem(RANK_KEY, JSON.stringify({ key, rank }));
    return old?.key === key ? old.rank : null;
  } catch { return null; }
}

function Board({ data }: { data: Rating }) {
  const { rows, league, me } = data;
  const box = useRef<HTMLDivElement>(null);
  const [joy, setJoy] = useState(false);
  const cut = league.next && rows.length > league.promote ? league.promote : 0;

  useLayoutEffect(() => {
    if ((me.rank ?? 0) > 5) box.current!.querySelector(".me3")?.scrollIntoView({ block: "center" });
    const seen = takeSeenRank(`${data.ends_at}|${league.tier}`, me.rank);
    if (!seen || !me.rank || seen <= me.rank || calm()) return;
    const items = [...box.current!.querySelectorAll<HTMLElement>("[data-rank]")];
    const step = items.length > 1 ? items[1].offsetTop - items[0].offsetTop : 0;
    const to = me.rank, from = Math.min(seen, items.length);
    const opt = { duration: 800, delay: 450, easing: "cubic-bezier(.3,1.25,.5,1)", fill: "backwards" as const };
    for (const el of items) {
      const r = Number(el.dataset.rank);
      if (r === to) {
        const anim = el.animate([{ transform: `translateY(${step * (from - to)}px)` }, { transform: "none" }], opt);
        anim.onfinish = () => setJoy(true);
      } else if (r > to && r <= from) el.animate([{ transform: `translateY(${-step}px)` }, { transform: "none" }], opt);
    }
  }, [data, league.tier, me.rank]);

  return (
    <div ref={box} className="relative">
      {rows.map((r) => (
        <div key={r.rank}>
          <div data-rank={r.rank} className={cx("tile3 mb-[11px] flex items-center gap-3 px-3.5 py-2.5 text-[17px] font-bold", r.is_me && "me3 relative z-[2]")}>
            <span className={cx("grid h-[30px] w-[30px] shrink-0 place-items-center rounded-full text-[16px] font-black tabular-nums", r.is_me ? "" : MEDAL[r.rank] ?? "text-muted")}>{r.rank}</span>
            <Initials name={r.name} size={42} />
            <span className="min-w-0 flex-1 truncate">{r.is_me ? "Siz" : r.name}</span>
            <span className="shrink-0 tabular-nums">{fmt(r.xp)} XP</span>
            {r.is_me && joy && <Confetti pieces={24} />}
          </div>
          {r.rank === cut && (
            <div className="mb-[11px] flex items-center gap-3 text-[14px] font-bold text-success" role="separator">
              <i className="h-[3px] flex-1 rounded bg-current opacity-35" />{league.next} ligaga o‘tish chegarasi<i className="h-[3px] flex-1 rounded bg-current opacity-35" />
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

export function RatingPage() {
  const { data, error } = useApi<Rating>("/rating");
  const { reload } = useStore();
  const [closed, setClosed] = useState(false);
  const last = data?.last && !closed ? data.last : null;
  useEffect(() => {
    document.body.classList.toggle("hide-nav", !!last);
    return () => document.body.classList.remove("hide-nav");
  }, [last]);

  if (!data) return <Page title="Liga">{error ? <p className="py-8 text-center text-muted">{error}</p> : <Loading />}</Page>;

  // O‘tgan hafta yakuni: bir marta ko‘rsatiladi
  if (last) {
    const up = last.moved > 0, down = last.moved < 0;
    return (
      <Reward closed={last.gems > 0} closedTitle="Hafta yakunlandi" closedSub={`${last.rank}-o‘rin uchun mukofot`} party={up || last.gems > 0} image={cupOf(last.to_tier)}
        title={up ? `${last.to} ligaga o‘tdingiz!` : down ? `Endi ${last.to} ligadasiz` : "Hafta yakunlandi"}
        sub={last.rank ? `${last.from} ligada ${last.rank}-o‘rin` : "O‘tgan hafta mashq qilmadingiz. Bu hafta qaytib chiqasiz."}
        gains={last.rank ? [{ art: "bolt", value: last.xp, label: "XP" }, ...(last.gems ? [{ art: "gem" as const, value: last.gems, prefix: "+", label: "olmos" }] : [])] : []}
        actions={<Btn onClick={() => { setClosed(true); window.scrollTo(0, 0); void api("/rating/seen", { method: "POST" }).then(reload).catch(() => {}); }}>Yangi hafta</Btn>} />
    );
  }

  const { league, me } = data;
  return (
    <div className="relative flex min-h-screen flex-col">
      <Sky quiet />
      <div className={cx(WRAP, "relative z-[1] px-4 pt-[calc(var(--safe-top)+14px)] text-center text-white")}>
        <Art name={cupOf(league.tier)} className="mx-auto w-[150px] animate-fl" />
        <h1 className="text-[33px] font-black leading-tight tracking-[-.4px]">{league.name} liga</h1>
        <p className="mx-auto mt-1 max-w-[330px] text-[16.5px] font-medium leading-snug">
          {league.next ? `Birinchi ${league.promote} o‘rin ${league.next} ligaga o‘tadi. Kamida ${league.min_xp} XP kerak` : "Eng yuqori liga. O‘rningizni saqlab qoling"}
        </p>
        <div className="mt-4 flex justify-center gap-2" aria-hidden>
          {league.all.map((n, i) => <Art key={n} name={cupOf(i)} size={36} className={i > league.tier ? "opacity-45 grayscale" : undefined} />)}
        </div>
      </div>
      <div className={cx(WRAP, "relative z-[1] mt-4 flex-1 rounded-t-[30px] bg-sheet px-4 pb-[calc(var(--nav)+26px)] pt-5")}>
        <div className="mb-3.5 flex items-baseline justify-between gap-3 px-1">
          <b className="text-[17px] font-extrabold">{me.rank ? `${me.rank}-o‘rindasiz` : "Hali o‘rin yo‘q"}</b>
          <span className="text-[15px] text-muted">{endsIn(data.ends_at)} qoldi</span>
        </div>
        {!me.rank && (
          <Tile className="mb-4 p-4">
            <p className="text-[16px] leading-snug">{data.rows.length ? "Bitta mashq yeching va jadvalga kiring." : "Bu hafta hali hech kim mashq qilmadi. Birinchi bo‘ling."}</p>
            <Btn small className="mb-1 mt-3.5" onClick={() => go("/lesson?mode=daily")}>Mashqni boshlash</Btn>
          </Tile>
        )}
        <Board data={data} />
        <p className="mt-3 text-center text-[14px] leading-snug text-muted">XP mashq, kartochka, o‘yin va takliflardan yig‘iladi. Birinchi uchlikka 60, 40 va 20 olmos beriladi.</p>
      </div>
    </div>
  );
}
