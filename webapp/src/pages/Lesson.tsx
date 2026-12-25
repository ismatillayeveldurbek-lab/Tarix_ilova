import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { CountUp } from "../components/CountUp";
import { Flag } from "../components/Icons";
import { Art, Bar, Btn, Chip, CloseBtn, Page, Row, WRAP, cx, go } from "../components/kit";
import { Confetti, FloatUp, calm } from "../components/motion";
import { QuestionView } from "../components/QuestionView";
import { ReportSheet } from "../components/ReportSheet";
import { Reward } from "../components/Reward";
import { Loading, toast } from "../components/ui";
import { api } from "../lib/api";
import { preload } from "../lib/art";
import { goBack, navigate } from "../lib/router";
import { useStore } from "../lib/store";
import { confirmDialog, haptic, tg } from "../lib/telegram";
import { useHeader } from "../lib/theme";
import type { AnswerResult, LessonFinish, Question } from "../lib/types";
import { useHideNav } from "../lib/useHideNav";

export type LessonMode = "daily" | "review" | "mixed" | "period" | "topic" | "next";

export function LessonPage({ mode, id }: { mode: LessonMode; id: number | null }) {
  const { reload } = useStore();
  const [questions, setQuestions] = useState<Question[] | null>(null);
  const [lessonId, setLessonId] = useState(0);
  const [idx, setIdx] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const [result, setResult] = useState<AnswerResult | null>(null);
  const [report, setReport] = useState(false);
  const [combo, setCombo] = useState(0);
  const [xp, setXp] = useState(0);
  const [correct, setCorrect] = useState(0);
  const [bestCombo, setBestCombo] = useState(0);
  const [end, setEnd] = useState<LessonFinish | null>(null);
  const [ending, setEnding] = useState(false);
  const sheet = useRef<HTMLDivElement>(null);
  const [sheetH, setSheetH] = useState(0);
  useHideNav();
  useHeader("plain");

  useEffect(() => {
    preload("bolt", "glass", "chest", "chest_open", "gem", "flame");
    api<{ lesson_id: number; questions: Question[] }>("/lessons", { body: { mode, id } })
      .then((r) => { setQuestions(r.questions); setLessonId(r.lesson_id); })
      .catch((e) => { toast(e.message, "error"); setQuestions([]); });
  }, [mode, id]);

  // Savollar ketayotganda oynani tasodifan yopib qo‘ymasin
  const active = !!questions?.length && !end;
  useEffect(() => {
    if (!active) return;
    tg?.enableClosingConfirmation?.();
    return () => tg?.disableClosingConfirmation?.();
  }, [active]);

  // Izoh varag‘i to‘g‘ri javobni to‘sib qo‘ymasin: kerak bo‘lsa sahifa suriladi
  useLayoutEffect(() => {
    if (!result || !sheet.current) { setSheetH(0); return; }
    const h = sheet.current.offsetHeight;
    setSheetH(h);
    const ok = document.querySelector("[data-ok]");
    if (!ok) return;
    const over = ok.getBoundingClientRect().bottom + 56 - (window.innerHeight - h);
    if (over > 0) requestAnimationFrame(() => window.scrollBy({ top: over, behavior: calm() ? "auto" : "smooth" }));
  }, [result]);

  if (!questions) return <Loading />;
  if (questions.length === 0) {
    return (
      <Page nav={false} title={mode === "review" ? "Xato qolmadi" : "Savol topilmadi"} art={mode === "review" ? "target" : "book"}>
        <p className="mb-6 text-[17px] leading-relaxed text-ink">
          {mode === "review"
            ? "Xato javob bergan savollaringiz shu yerga tushadi va 1, 2, 4, 7, 15, 30 kunlik oraliqlarda qayta beriladi."
            : "Bu bo‘limga savollar tez orada qo‘shiladi."}
        </p>
        <Btn onClick={() => go("/lesson?mode=mixed", true)}>Aralash mashq</Btn>
        <Btn tone="plain" className="mt-3.5" onClick={() => go("/", true)}>Bosh sahifa</Btn>
      </Page>
    );
  }

  const total = questions.length;
  if (end) return <LessonEnd end={end} best={bestCombo} mode={mode} id={id} />;

  const q = questions[idx];
  const last = idx + 1 >= total;

  async function choose(key: string) {
    if (selected || result) return;
    setSelected(key);
    try {
      const r = await api<AnswerResult>("/answers", { body: { lesson_id: lessonId, question_id: q.id, option: key } });
      setResult(r);
      if (r.is_correct) haptic.success(); else haptic.error();
      if (r.referral_bonus) toast(`Taklif bonusi: +${r.referral_bonus} XP`, "success");
      const c = r.is_correct ? combo + 1 : 0;
      setCombo(c);
      setBestCombo((b) => Math.max(b, c));
      setCorrect((n) => n + (r.is_correct ? 1 : 0));
      setXp((n) => n + r.xp + r.referral_bonus);
    } catch (e) {
      setSelected(null);
      toast((e as Error).message, "error");
    }
  }

  async function next() {
    haptic.tap();
    if (!last) {
      setIdx(idx + 1);
      setSelected(null);
      setResult(null);
      window.scrollTo(0, 0);
      return;
    }
    if (ending) return;
    setEnding(true);
    try {
      setEnd(await api<LessonFinish>(`/lessons/${lessonId}/finish`, { method: "POST" }));
      window.scrollTo(0, 0);
      void reload();
    } catch (e) {
      toast((e as Error).message, "error");
      setEnding(false);
    }
  }

  async function quit() {
    if ((idx === 0 && !result) || (await confirmDialog("Mashqni to‘xtatasizmi? Berilgan javoblar saqlanadi."))) {
      void reload();
      goBack();
    }
  }

  const ok = result?.is_correct;
  return (
    <div className="min-h-screen">
      <div className="sticky top-0 z-10 bg-canvas">
        <div className={cx(WRAP, "flex items-center gap-2.5 px-3.5 pb-2.5 pt-[calc(var(--safe-top)+12px)]")}>
          <CloseBtn onClick={quit} />
          <Bar value={(idx + (result ? 1 : 0)) / total} tone="green" className="!h-5 flex-1 !rounded-[10px]" />
          <Chip art="bolt" label={`${xp} XP`}><CountUp value={xp} /></Chip>
        </div>
      </div>

      <div key={q.id} className={cx(WRAP, "animate-rise px-4 pt-3")} style={{ paddingBottom: sheetH ? sheetH + 60 : "calc(var(--safe-bottom) + 40px)" }}>
        <QuestionView q={q} selected={selected} correct={result?.correct_option} locked={!!selected} onSelect={choose} />
      </div>

      {result && (
        <div ref={sheet} className={cx("fb3", ok ? "y" : "n")} role="status">
          {ok && <Confetti pieces={combo >= 3 ? 36 : 18} />}
          <div className={cx(WRAP, "relative")}>
            <Art name={ok ? "bolt" : "glass"} className="absolute -top-[50px] right-4 h-[92px] w-[92px] animate-pop [animation-delay:.12s]" />
            {ok && <FloatUp className="right-[88px] top-1 text-[20px]">+{result.xp} XP</FloatUp>}
            <div className="max-h-[58vh] overflow-y-auto px-[18px] pt-5">
              <h2 className="pr-24 text-[25px] font-black leading-tight">{ok ? (combo > 1 ? `${combo} ta ketma-ket!` : "To‘g‘ri!") : "Eslab qoling"}</h2>
              {result.explanation && <p className="mt-2 whitespace-pre-line text-[16.5px] leading-[1.45]">{result.explanation}</p>}
              <p className="mt-2.5 text-[15px] leading-snug">
                {result.source}{!ok && <>{result.source && ". "}Savol takrorlash ro‘yxatiga qo‘shildi.</>}
              </p>
            </div>
            <div className="flex items-center gap-3 px-[18px] pb-[calc(var(--safe-bottom)+24px)] pt-4">
              <button type="button" onClick={() => setReport(true)} aria-label="Savolda xato bor" title="Savolda xato bor"
                className="press grid h-[58px] w-[52px] shrink-0 place-items-center rounded-[18px] bg-white/20"><Flag size={22} /></button>
              <Btn onClick={next} disabled={ending}>{last ? "Yakunlash" : "Keyingi savol"}</Btn>
            </div>
          </div>
        </div>
      )}
      <span className="sr-only" aria-live="polite">{correct} ta to‘g‘ri javob</span>
      {report && <ReportSheet questionId={q.id} onClose={() => setReport(false)} />}
    </div>
  );
}

function LessonEnd({ end, best, mode, id }: { end: LessonFinish; best: number; mode: LessonMode; id: number | null }) {
  const pct = Math.round((end.correct / end.total) * 100);
  const wrong = end.total - end.correct;
  const again = `/lesson?mode=${mode === "daily" || mode === "review" ? "mixed" : mode}${id ? `&id=${id}` : ""}&r=${Date.now() % 100000}`;
  return (
    <Reward closed={end.gems > 0} closedSub={`${end.correct} ta to‘g‘ri javob uchun`} party={pct >= 60} image={pct >= 60 ? "bolt" : "book"}
      title={pct >= 80 ? "Zo‘r natija!" : pct >= 50 ? "Yaxshi natija!" : "Mashq tugadi"}
      sub={wrong === 0 ? `${end.total} ta savolning hammasi to‘g‘ri`
        : `${end.total} savoldan ${end.correct} tasi to‘g‘ri${best >= 3 ? `, eng uzun seriya ${best} ta` : ""}. ${wrong} ta xato takrorlashga tushdi.`}
      gains={[
        { art: "bolt", value: end.xp, prefix: "+", label: "XP" },
        ...(end.gems > 0 ? [{ art: "gem" as const, value: end.gems, prefix: "+", label: "olmos" }] : []),
        { art: "flame", value: end.streak, label: "kun" },
      ]}
      extra={end.quests.chest.ready && !end.quests.chest.opened
        ? <Row icon={<Art name="chest" size={50} className="animate-wob" />} title="Kunlik sandiq tayyor" sub="Uchala vazifa bajarildi" onClick={() => go("/sandiq", true)} />
        : undefined}
      actions={<>
        <Btn onClick={() => go(again, true)}>Yana mashq qilish</Btn>
        <div className="grid grid-cols-2 gap-3">
          <Btn tone="plain" onClick={() => navigate("/rating", true)}>Liga</Btn>
          <Btn tone="plain" onClick={() => navigate("/", true)}>Bosh sahifa</Btn>
        </div>
      </>} />
  );
}
