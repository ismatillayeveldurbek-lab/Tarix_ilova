import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ChevronLeft } from "../components/Icons";
import { Art, Bar, Btn, CloseBtn, Foot, Head, Page, Row, Tag, Tile, WRAP, cx, go } from "../components/kit";
import { QuestionView } from "../components/QuestionView";
import { Reward } from "../components/Reward";
import { Loading, Sheet, toast } from "../components/ui";
import { api } from "../lib/api";
import { goBack } from "../lib/router";
import { useStore } from "../lib/store";
import { confirmDialog, haptic, tg } from "../lib/telegram";
import { useHeader } from "../lib/theme";
import type { Question } from "../lib/types";
import { useHideNav } from "../lib/useHideNav";

type Info = {
  config: { name: string; count: number; minutes: number; max_score: number; grades: { min_percent: number; grade: string }[] } | null;
  open_exam_id: number | null;
  history: { id: number; date: string; score: number; grade: string }[];
};
type Running = { id: number; name: string; deadline: string; now: string; questions: Question[] };
type ResultItem = Question & { correct_option: string; is_correct: boolean; explanation: string; source: string; points: number };
type Result = { score: number; max_score: number; percent: number; grade: string; correct: number; total: number; gems: number; items: ResultItem[] };

export function ExamPage() {
  const [info, setInfo] = useState<Info | null>(null);
  const [running, setRunning] = useState<Running | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);

  const load = useCallback(() => api<Info>("/exam").then(setInfo).catch((e) => toast(e.message, "error")), []);
  useEffect(() => { void load(); }, [load]);

  async function start() {
    setBusy(true);
    try {
      setRunning(await api<Running>("/exam/start", { method: "POST" }));
      haptic.tap();
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setBusy(false);
    }
  }

  useHideNav(!!(running || result));

  if (result) return <ExamResult result={result} onDone={() => { setResult(null); void load(); }} />;
  if (running) return <ExamRunner exam={running} onFinish={(r) => { setRunning(null); setResult(r); }} />;
  if (!info) return <Loading />;
  return <ExamIntro info={info} busy={busy} onStart={start} />;
}

const day = (iso: string) => { const d = new Date(iso); return `${String(d.getDate()).padStart(2, "0")}.${String(d.getMonth() + 1).padStart(2, "0")}.${d.getFullYear()}`; };

function ExamIntro({ info, busy, onStart }: { info: Info; busy: boolean; onStart: () => void }) {
  const c = info.config;
  if (!c) {
    return (
      <Page title="Sinov imtihoni" art="swords">
        <p className="mb-6 text-[17px] leading-relaxed text-ink">Imtihon formati hali sozlanmagan. Hozircha mavzular bo‘yicha mashq qiling.</p>
        <Btn onClick={() => go("/lesson?mode=mixed")}>Aralash test</Btn>
      </Page>
    );
  }
  return (
    <Page title="Sinov imtihoni" sub={c.name.toLowerCase().startsWith("sinov imtihoni") ? "Vaqtga qarab, haqiqiy imtihondagidek" : c.name} art="swords">
      <Tile className="p-4">
        <div className="grid grid-cols-3 divide-x-2 divide-line text-center">
          {([["savol", c.count], ["daqiqa", c.minutes], ["ball", c.max_score]] as const).map(([l, v]) => (
            <div key={l}><div className="text-[28px] font-black leading-none tabular-nums">{v}</div><div className="mt-1 text-[15px] text-muted">{l}</div></div>
          ))}
        </div>
        <Btn disabled={busy} onClick={onStart} className="mb-1 mt-5">{info.open_exam_id ? "Davom ettirish" : "Imtihonni boshlash"}</Btn>
      </Tile>

      <Head className="mt-8">Qoidalar</Head>
      <div className="mt-3.5 grid gap-3">
        <Row icon={<Art name="glass" size={46} />} title="Soat to‘xtamaydi" sub="Vaqt tugasa, imtihon o‘zi yakunlanadi" />
        <Row icon={<Art name="shield" size={46} />} title="Javoblar darhol saqlanadi" sub="Ilovani yopsangiz ham, qaytib davom ettirasiz" />
        <Row icon={<Art name="book" size={46} />} title="Izohlar oxirida" sub="Savollar orasida bemalol o‘tishingiz mumkin" />
      </div>

      {c.grades.length > 0 && (
        <>
          <Head className="mt-8">Darajalar</Head>
          <div className="mt-3.5 grid grid-cols-3 gap-3">
            {c.grades.map((g) => (
              <Tile key={g.grade} className="px-2 pb-3 pt-2.5 text-center">
                <div className="text-[23px] font-black leading-tight">{g.grade}</div><div className="text-[14px] tabular-nums text-muted">{g.min_percent}% dan</div>
              </Tile>
            ))}
          </div>
          <p className="mt-3 px-1 text-[14px] leading-snug text-muted">Bu taxminiy namuna. Rasmiy format e’lon qilingach moslashtiriladi.</p>
        </>
      )}

      {info.history.length > 0 && (
        <>
          <Head className="mt-8">Oldingi natijalar</Head>
          <div className="mt-3.5 grid gap-3">
            {info.history.map((h) => (
              <Tile key={h.id} className="flex items-center gap-3 px-3.5 py-3">
                <span className="grid h-11 min-w-11 place-items-center rounded-[14px] bg-sheet px-2 text-[17px] font-black">{h.grade}</span>
                <div className="min-w-0 flex-1">
                  <div className="flex justify-between gap-2 text-[16px]"><b className="font-extrabold tabular-nums">{h.score} / {c.max_score}</b><span className="text-[14px] tabular-nums text-muted">{day(h.date)}</span></div>
                  <Bar thin value={h.score / c.max_score} tone="blue" className="mt-1.5" />
                </div>
              </Tile>
            ))}
          </div>
        </>
      )}
    </Page>
  );
}

function clock(ms: number): string {
  const s = Math.max(0, Math.floor(ms / 1000));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = s % 60;
  return (h ? `${h}:${String(m).padStart(2, "0")}` : `${m}`) + `:${String(sec).padStart(2, "0")}`;
}

function ExamRunner({ exam, onFinish }: { exam: Running; onFinish: (r: Result) => void }) {
  const { reload } = useStore();
  const [answers, setAnswers] = useState<Record<number, string>>(() =>
    Object.fromEntries(exam.questions.filter((q) => q.chosen).map((q) => [q.id, q.chosen!])));
  const [idx, setIdx] = useState(0);
  const [grid, setGrid] = useState(false);
  const offset = useMemo(() => new Date(exam.now).getTime() - Date.now(), [exam.now]);
  const deadline = useMemo(() => new Date(exam.deadline).getTime(), [exam.deadline]);
  const [left, setLeft] = useState(deadline - (Date.now() + offset));
  const finishing = useRef(false);
  useHeader("plain");

  const finish = useCallback(async () => {
    if (finishing.current) return;
    finishing.current = true;
    try {
      const r = await api<Result>(`/exam/${exam.id}/finish`, { method: "POST" });
      haptic.success();
      void reload();
      onFinish(r);
    } catch (e) {
      finishing.current = false;
      toast((e as Error).message, "error");
    }
  }, [exam.id, onFinish, reload]);

  useEffect(() => {
    const id = setInterval(() => {
      const l = deadline - (Date.now() + offset);
      setLeft(l);
      if (l <= 0) void finish();
    }, 500);
    return () => clearInterval(id);
  }, [deadline, offset, finish]);

  useEffect(() => {
    tg?.enableClosingConfirmation?.();
    return () => tg?.disableClosingConfirmation?.();
  }, []);

  useEffect(() => { window.scrollTo(0, 0); }, [idx]);

  const q = exam.questions[idx];
  const answered = Object.keys(answers).length;

  async function choose(key: string) {
    haptic.select();
    const prev = answers[q.id];
    setAnswers((a) => ({ ...a, [q.id]: key }));
    try {
      await api(`/exam/${exam.id}/answer`, { method: "PUT", body: { question_id: q.id, option: key } });
    } catch (e) {
      setAnswers((a) => { const c = { ...a }; if (prev) c[q.id] = prev; else delete c[q.id]; return c; });
      toast((e as Error).message, "error");
      if ((e as { status?: number }).status === 409) void finish();
    }
  }

  async function askFinish() {
    const rest = exam.questions.length - answered;
    const msg = rest > 0 ? `${rest} ta savolga javob berilmagan. Imtihonni yakunlaysizmi?` : "Imtihonni yakunlaysizmi?";
    if (await confirmDialog(msg)) void finish();
  }

  const warn = left < 5 * 60000;
  return (
    <div className="min-h-screen">
      <div className="sticky top-0 z-10 bg-canvas">
        <div className={cx(WRAP, "px-3.5 pb-2.5 pt-[calc(var(--safe-top)+12px)]")}>
          <div className="flex items-center gap-2">
            <CloseBtn onClick={() => goBack()} label="Chiqish. Soat to‘xtamaydi" />
            <div role="timer" className={cx("tile3 flex h-11 items-center gap-1.5 !rounded-full pl-1.5 pr-3.5 text-[17px] font-extrabold tabular-nums", warn && "text-danger")}>
              <Art name="glass" size={32} />{clock(left)}
            </div>
            <button type="button" onClick={() => { haptic.tap(); setGrid(true); }} aria-label="Savollar ro‘yxati"
              className="tile3 press ml-auto h-11 !rounded-full px-4 text-[16px] font-extrabold tabular-nums">{answered}/{exam.questions.length}</button>
          </div>
          <Bar thin tone="green" value={answered / exam.questions.length} className="mt-3" />
        </div>
      </div>
      <div key={q.id} className={cx(WRAP, "animate-rise px-4 pb-[calc(var(--safe-bottom)+130px)] pt-2")}>
        <p className="mb-1 text-[15px] font-extrabold tabular-nums text-link">{idx + 1}-savol</p>
        <QuestionView q={q} selected={answers[q.id] ?? null} onSelect={choose} />
      </div>
      <Foot>
        <div className="flex gap-3">
          <button type="button" disabled={idx === 0} onClick={() => { haptic.tap(); setIdx(idx - 1); }} aria-label="Oldingi savol"
            className="btn3 plain !w-[62px] shrink-0 !px-0"><ChevronLeft size={24} /></button>
          {idx + 1 < exam.questions.length
            ? <Btn onClick={() => { haptic.tap(); setIdx(idx + 1); }}>Keyingi</Btn>
            : <Btn onClick={askFinish}>Yakunlash</Btn>}
        </div>
      </Foot>
      {grid && (
        <Sheet onClose={() => setGrid(false)}>
          <Head right={`${answered}/${exam.questions.length} javob`}>Savollar</Head>
          <div className="mt-4 grid grid-cols-6 gap-2.5">
            {exam.questions.map((qq, i) => (
              <button key={qq.id} type="button" onClick={() => { setIdx(i); setGrid(false); }} aria-current={i === idx || undefined}
                className={cx("press aspect-square rounded-[14px] text-[16px] font-extrabold tabular-nums",
                  answers[qq.id] ? "bg-[#2566f0] text-white shadow-[0_3px_0_#1746b4]" : "bg-panel text-muted shadow-[0_3px_0_var(--edge)]",
                  i === idx && "outline-3 outline-offset-2 outline-[#ffc71f] outline-solid")}>{i + 1}</button>
            ))}
          </div>
          <Btn onClick={askFinish} className="mt-6">Imtihonni yakunlash</Btn>
        </Sheet>
      )}
    </div>
  );
}

function ExamResult({ result, onDone }: { result: Result; onDone: () => void }) {
  const [open, setOpen] = useState<number | null>(null);
  const item = open !== null ? result.items[open] : null;
  const wrong = result.total - result.correct;
  return (
    <>
      <Reward closed={result.gems > 0} closedTitle="Imtihon yakunlandi" closedSub={`${result.correct} ta to‘g‘ri javob uchun`} party={result.percent >= 60} image="swords"
        title={/[A-Z]/i.test(result.grade) ? `Daraja: ${result.grade}` : "Yana mashq qiling"} sub={`${result.score} / ${result.max_score} ball, ${Math.round(result.percent)}%. Bu taxminiy natija.`}
        gains={[
          { art: "bolt", value: result.correct, label: "to‘g‘ri" }, { art: "target", value: wrong, label: "xato" },
          ...(result.gems > 0 ? [{ art: "gem" as const, value: result.gems, prefix: "+", label: "olmos" }] : []),
        ]}
        actions={<Btn onClick={onDone}>Davom etish</Btn>}
        below={<>
          <Head>Savollar tahlili</Head>
          <p className="mt-1 px-1 text-[15px] leading-snug text-muted">Raqamni bosib izohni o‘qing.{wrong > 0 && " Xato javoblar takrorlashga tushdi."}</p>
          <div className="mt-4 grid grid-cols-6 gap-2.5">
            {result.items.map((it, i) => (
              <button key={it.id} type="button" onClick={() => { haptic.tap(); setOpen(i); }} aria-label={`${i + 1}-savol, ${it.is_correct ? "to‘g‘ri" : "xato"}`}
                className={cx("press aspect-square rounded-[14px] text-[16px] font-extrabold tabular-nums text-white",
                  it.is_correct ? "bg-[#128a52] shadow-[0_3px_0_#0a6139]" : "bg-[#d8312f] shadow-[0_3px_0_#971a1c]")}>{i + 1}</button>
            ))}
          </div>
        </>} />
      {item && (
        <Sheet onClose={() => setOpen(null)}>
          <QuestionView small q={item} selected={item.chosen || null} correct={item.correct_option} locked onSelect={() => {}} />
          <div className="mt-4 grid gap-3">
            {!item.chosen && <div><Tag tone="red">Javob berilmagan</Tag></div>}
            {(item.explanation || item.source) && (
              <Tile className="p-3.5">
                {item.explanation && <p className="whitespace-pre-line text-[16px] leading-[1.5]">{item.explanation}</p>}
                {item.source && <p className="mt-2 text-[15px] text-muted">{item.source}</p>}
              </Tile>
            )}
            <div className="mt-1 grid grid-cols-2 gap-3">
              <Btn small tone="plain" disabled={open === 0} onClick={() => setOpen(open! - 1)}>Oldingi</Btn>
              <Btn small disabled={open! + 1 >= result.items.length} onClick={() => setOpen(open! + 1)}>Keyingi</Btn>
            </div>
          </div>
        </Sheet>
      )}
    </>
  );
}
