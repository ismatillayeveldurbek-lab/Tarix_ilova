import { useCallback, useEffect, useRef, useState } from "react";
import { Check, Cross } from "../components/Icons";
import { CountUp } from "../components/CountUp";
import { Art, Bar, Btn, Chip, CloseBtn, Head, Page, Row, Sky, Tag, Tile, WRAP, cx, fmt } from "../components/kit";
import { Confetti } from "../components/motion";
import { Reward } from "../components/Reward";
import { Loading, toast } from "../components/ui";
import { api } from "../lib/api";
import { preload } from "../lib/art";
import { navigate } from "../lib/router";
import { useStore } from "../lib/store";
import { confirmDialog, haptic } from "../lib/telegram";
import { useHideNav } from "../lib/useHideNav";

type Side = { id: string; title: string; year?: string; source?: string };
type Pair = { index: number; total: number; a: Side; b: Side };
type Info = { xp_today: number; xp_cap: number; rounds_today: number; can_resume: boolean; pairs: number; seconds: number };
type Answer = { correct: boolean; earlier: "a" | "b"; a: Side; b: Side; points: number; score: number; combo: number; multiplier: number; left_ms: number; last: boolean };
type Result = {
  round: number; correct: number; wrong: number; answered: number; total: number; score: number; best_combo: number;
  accuracy: number; xp: number; xp_note: string; xp_today: number; xp_cap: number; gems: number;
  mistakes: { a: Side; b: Side; picked: "a" | "b"; earlier: "a" | "b" }[];
};
const roundNote = (n: number) => (n <= 2 ? "XP to‘liq beriladi" : n === 3 ? "XP yarmi beriladi" : "XP berilmaydi");

/** Voqea kartasi. Javobgacha faqat nomi: darslik va sinf davrni aytib qo‘yadi */
function EventCard({ side, which, ans, picked, disabled, onPick }: {
  side: Side; which: "a" | "b"; ans: Answer | null; picked: "a" | "b" | null; disabled: boolean; onPick: () => void;
}) {
  const shown = ans ? ans[which] : side;
  const win = ans?.earlier === which;
  const n = shown.title.length, y = shown.year?.length ?? 0;
  return (
    <button type="button" disabled={disabled} onClick={onPick}
      className={cx("hue relative flex min-h-[132px] w-full flex-1 flex-col items-center justify-center rounded-[28px] px-[18px] py-4 text-center transition duration-200",
        which === "a" ? "orange" : "violet", !ans && "press", !ans && picked === which && "scale-[.98]",
        win && "outline-[6px] -outline-offset-2 outline-[#ffc71f] outline-solid", ans && !win && "brightness-[.84] saturate-[.55]",
        ans && !ans.correct && picked === which && "animate-shake")}>
      <span className={cx("font-extrabold leading-[1.2]", n > 90 ? "text-[17px]" : n > 45 ? "text-[20px]" : "text-[25px]")}>{shown.title}</span>
      {ans && (
        <>
          <span className={cx("mt-2 animate-pop font-black leading-none tracking-[-.5px]", y <= 6 ? "text-[50px]" : y <= 14 ? "text-[33px]" : "text-[25px]")}>{shown.year}</span>
          <span className="mt-2 text-[14.5px] font-medium leading-snug">{shown.source}</span>
        </>
      )}
    </button>
  );
}

export function OldinPage() {
  const { reload } = useStore();
  const [info, setInfo] = useState<Info | null>(null);
  const [phase, setPhase] = useState<"intro" | "count" | "play" | "result">("intro");
  const [count, setCount] = useState(3);
  const [sid, setSid] = useState(0);
  const [pair, setPair] = useState<Pair | null>(null);
  const [ans, setAns] = useState<Answer | null>(null);
  const [picked, setPicked] = useState<"a" | "b" | null>(null);
  const [score, setScore] = useState(0);
  const [mult, setMult] = useState(1);
  const [left, setLeft] = useState(60_000);
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const deadline = useRef<number | null>(null); // soat yurayotganda: performance.now() bo‘yicha tugash vaqti
  const finishing = useRef(false);
  const alive = useRef(true);
  useHideNav(phase !== "intro");

  const loadInfo = useCallback(() => api<Info>("/v1/games/oldin").then(setInfo).catch((e) => toast(e.message, "error")), []);
  useEffect(() => { void loadInfo(); preload("bolt", "chest", "chest_open", "gem"); }, [loadInfo]);
  useEffect(() => { alive.current = true; return () => { alive.current = false; }; }, []);
  useEffect(() => { window.scrollTo(0, 0); }, [phase]);

  const finish = useCallback(async (id: number) => {
    if (finishing.current) return;
    finishing.current = true;
    deadline.current = null;
    try {
      setResult(await api<Result>(`/v1/games/${id}/finish`, { method: "POST" }));
      setPhase("result");
      haptic.success();
      void reload();
    } catch (e) {
      finishing.current = false;
      toast((e as Error).message, "error");
    }
  }, [reload]);

  // Soat faqat savol ochiq turganda yuradi (server ham shunday hisoblaydi)
  useEffect(() => {
    if (phase !== "play") return;
    const t = setInterval(() => {
      if (deadline.current === null) return;
      const l = Math.max(0, deadline.current - performance.now());
      setLeft(l);
      if (l <= 0) void finish(sid);
    }, 100);
    return () => clearInterval(t);
  }, [phase, sid, finish]);

  async function begin() {
    setPhase("count");
    for (const n of [3, 2, 1]) {
      setCount(n);
      haptic.tap();
      await new Promise((r) => setTimeout(r, 650));
      if (!alive.current) return; // foydalanuvchi chiqib ketdi: o‘yin boshlanmaydi
    }
    try {
      const st = await api<{ session_id: number; pair: Pair | null; left_ms: number; score: number; combo: number }>("/v1/games/oldin/start", { method: "POST" });
      finishing.current = false;
      setSid(st.session_id);
      setScore(st.score);
      setMult(st.combo >= 6 ? 3 : st.combo >= 3 ? 2 : 1);
      setResult(null);
      if (!st.pair) return finish(st.session_id);
      setPair(st.pair);
      setAns(null);
      setPicked(null);
      setLeft(st.left_ms);
      deadline.current = performance.now() + st.left_ms;
      setPhase("play");
    } catch (e) {
      toast((e as Error).message, "error");
      setPhase("intro");
    }
  }

  async function pick(which: "a" | "b") {
    if (busy || ans) return;
    setBusy(true);
    setPicked(which);
    try {
      const r = await api<Answer>(`/v1/games/${sid}/answer`, { body: { pick: which } });
      deadline.current = null; // izoh o‘qilayotganda soat to‘xtaydi
      setLeft(r.left_ms);
      setAns(r);
      setScore(r.score);
      setMult(r.multiplier);
      if (r.correct) haptic.success(); else haptic.error();
    } catch (e) {
      toast((e as Error).message, "error");
      void finish(sid);
    } finally {
      setBusy(false);
    }
  }

  async function next() {
    if (!ans) return;
    if (ans.last || left <= 0) return finish(sid);
    setBusy(true);
    try {
      const r = await api<{ pair: Pair | null; left_ms: number; finished: boolean }>(`/v1/games/${sid}/next`, { method: "POST" });
      if (r.finished || !r.pair) return finish(sid);
      setPair(r.pair);
      setAns(null);
      setPicked(null);
      setLeft(r.left_ms);
      deadline.current = performance.now() + r.left_ms;
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setBusy(false);
    }
  }

  async function quit() {
    if (!(await confirmDialog("O‘yinni to‘xtatasizmi? Keyin davom ettirishingiz mumkin."))) return;
    deadline.current = null;
    void loadInfo();
    void reload();
    setPhase("intro");
  }

  // ---------- Kirish ----------
  if (phase === "intro") {
    const round = info ? info.rounds_today + (info.can_resume ? 0 : 1) : 1;
    return (
      <Page title="Qaysi biri oldin?" sub="Ikki voqeadan avval bo‘lganini toping" art="glass">
        {!info ? <Loading /> : (
          <div className="grid gap-3">
            <Tile className="p-4">
              <div className="flex items-baseline justify-between gap-3">
                <b className="text-[18px] font-extrabold">Bugungi XP</b>
                <b className="text-[17px] font-extrabold tabular-nums">{info.xp_today} / {info.xp_cap}</b>
              </div>
              <Bar value={info.xp_today / info.xp_cap} className="mt-2.5" />
              <p className="mt-2 text-[15px] text-muted">{round}-o‘yin: {roundNote(round)}</p>
              <Btn onClick={begin} className="mb-1 mt-4">{info.can_resume ? "Davom ettirish" : "Boshlash"}</Btn>
            </Tile>
            <Head className="mt-5">Qanday o‘ynaladi</Head>
            <Row icon={<Art name="glass" size={46} />} title={`${info.seconds} soniya, ${info.pairs} ta juftlik`} sub="Boshida oraliq 500 yil, oxirida 10 yildan kam" />
            <Row icon={<Art name="bolt" size={46} />} title="Ketma-ket topsangiz, ochko oshadi" sub="3 ta to‘g‘ri javob ×2, 6 ta to‘g‘ri javob ×3" />
            <Row icon={<Art name="book" size={46} />} title="Javobdan keyin soat to‘xtaydi" sub="Yillar va darslik betini bemalol o‘qing. Xatolar takrorlashga tushadi" />
          </div>
        )}
      </Page>
    );
  }

  // ---------- 3-2-1 ----------
  if (phase === "count") {
    return (
      <div className="grid min-h-screen place-items-center">
        <Sky quiet />
        <div key={count} className="relative z-[1] animate-pop text-[150px] font-black leading-none text-white">{count}</div>
      </div>
    );
  }

  // ---------- Natija ----------
  if (phase === "result" && result) {
    return (
      <Reward closed={result.gems > 0} closedSub={`${result.correct} ta to‘g‘ri javob uchun`} party={result.accuracy >= 60 && result.answered >= 3}
        image={result.accuracy >= 60 ? "bolt" : "glass"} title={result.accuracy >= 80 && result.answered >= 5 ? "Zo‘r natija!" : "O‘yin tugadi"}
        sub={`${fmt(result.score)} ochko. ${result.answered} juftlikdan ${result.correct} tasi to‘g‘ri, eng uzun seriya ${result.best_combo} ta.`}
        gains={[
          { art: "bolt", value: result.xp, prefix: "+", label: "XP" },
          ...(result.gems > 0 ? [{ art: "gem" as const, value: result.gems, prefix: "+", label: "olmos" }] : []),
          { art: "target", value: result.accuracy, suffix: "%", label: "aniqlik" },
        ]}
        extra={result.xp < 1 || result.xp_today >= result.xp_cap ? <p className="text-[15px] font-medium">{result.xp_note}</p> : undefined}
        actions={<>
          <Btn onClick={() => { void loadInfo(); setPhase("intro"); }}>Yana o‘ynash</Btn>
          <Btn tone="plain" onClick={() => navigate("/", true)}>Bosh sahifa</Btn>
        </>}
        below={result.mistakes.length > 0 && (
          <>
            <Head right={<Tag tone="red">takrorlashga tushdi</Tag>}>Xatolar</Head>
            <div className="mt-3.5 grid gap-3">
              {result.mistakes.map((m, i) => (
                <Tile key={i} className="px-3.5 py-1.5">
                  {(["a", "b"] as const).map((w) => (
                    <div key={w} className="flex gap-3 border-line py-2.5 [&+&]:border-t">
                      <span className={cx("mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-[9px] text-white", m.earlier === w ? "bg-[#128a52]" : "bg-[#d8312f]")}>
                        {m.earlier === w ? <Check size={16} /> : <Cross size={16} />}
                      </span>
                      <div className="min-w-0 flex-1">
                        <div className="text-[16px] font-bold leading-snug">{m[w].title}</div>
                        <div className="mt-0.5 text-[15px] leading-snug text-muted"><b className="font-extrabold text-ink">{m[w].year}</b>. {m[w].source}</div>
                      </div>
                    </div>
                  ))}
                </Tile>
              ))}
            </div>
          </>
        )} />
    );
  }

  // ---------- O‘yin ----------
  if (!pair || !info) return <Loading />;
  const secs = Math.ceil(left / 1000);
  return (
    <div className="flex min-h-[100dvh] flex-col">
      <Sky quiet />
      <div className={cx(WRAP, "relative z-[1] flex items-center gap-2 px-3.5 pb-1 pt-[calc(var(--safe-top)+12px)]")}>
        <CloseBtn onClick={quit} />
        <div className="tile3 flex h-11 min-w-0 flex-1 items-center gap-1.5 !rounded-full pl-1.5 pr-3.5" role="timer">
          <Art name="glass" size={32} />
          <Bar value={left / (info.seconds * 1000)} tone={secs <= 10 ? "red" : undefined} className="flex-1" />
          <b className={cx("w-7 text-right text-[17px] font-extrabold tabular-nums", secs <= 10 && "text-danger")}>{secs}</b>
        </div>
        <Chip art="bolt" label={`${score} ochko`}><CountUp value={score} /></Chip>
      </div>
      <div className={cx(WRAP, "relative z-[1] flex flex-1 flex-col px-4 pb-[calc(var(--safe-bottom)+20px)]")}>
        <h1 className="flex items-center justify-center gap-2.5 py-3 text-center text-[27px] font-black leading-tight tracking-[-.4px] text-white">
          Qaysi biri oldin?{mult > 1 && <span key={mult} className="animate-pop rounded-xl bg-gold px-2.5 py-0.5 text-[20px] text-gold-ink">×{mult}</span>}
        </h1>
        <div key={pair.index} className="relative flex max-h-[560px] flex-1 animate-rise flex-col gap-[18px]">
          <EventCard side={pair.a} which="a" ans={ans} picked={picked} disabled={busy || !!ans} onPick={() => pick("a")} />
          <EventCard side={pair.b} which="b" ans={ans} picked={picked} disabled={busy || !!ans} onPick={() => pick("b")} />
          <div className="pointer-events-none absolute left-1/2 top-1/2 z-[3] -translate-x-1/2 -translate-y-1/2">
            <span key={ans ? "x" : "y"} className={cx("grid h-[58px] w-[58px] place-items-center rounded-full text-[17px] font-black",
              !ans ? "bg-white text-[#12213f] shadow-[0_5px_0_#b9c9e3]" : ans.correct ? "animate-pop bg-[#128a52] text-white shadow-[0_5px_0_#0a6139]" : "animate-pop bg-[#d8312f] text-white shadow-[0_5px_0_#971a1c]")}>
              {!ans ? "yoki" : ans.correct ? `+${ans.points}` : <Cross size={28} />}
            </span>
            {ans?.correct && <Confetti pieces={26} />}
          </div>
        </div>
        <div className="mt-[22px] min-h-[64px]">
          {ans ? <Btn disabled={busy} onClick={next} className="animate-rise">{ans.last || left <= 0 ? "Yakunlash" : "Keyingi juftlik"}</Btn>
            : <p className="pt-3 text-center text-[16px] font-semibold tabular-nums text-white">{pair.index}/{pair.total}-juftlik</p>}
        </div>
      </div>
    </div>
  );
}
