import { CountUp } from "../components/CountUp";
import { Art, Bar, Head, Page, Row, Tag, Tile, go } from "../components/kit";
import { ProgressRing } from "../components/motion";
import { Loading } from "../components/ui";
import type { Progress, TopicProgress } from "../lib/types";
import { useApi } from "../lib/useApi";
import { useState } from "react";
import { ChevronRight } from "../components/Icons";
import { cx } from "../components/kit";
import { haptic } from "../lib/telegram";

const tone = (p: number) => (p >= 80 ? "green" : p >= 40 ? undefined : "red") as "green" | "red" | undefined;
const open = (id: number) => go(`/lesson?mode=topic&id=${id}`);

function TopicRow({ t }: { t: TopicProgress }) {
  return (
    <button type="button" onClick={() => open(t.id)} className="press block w-full border-line py-3 text-left [&+&]:border-t">
      <span className="flex items-baseline justify-between gap-3">
        <span className="text-[16px] font-bold leading-snug">{t.name}</span>
        <b className="text-[16px] font-extrabold tabular-nums">{t.percent}%</b>
      </span>
      {t.answered > 0 && <Bar thin value={t.percent / 100} tone={tone(t.percent)} className="mt-2" />}
      <span className="mt-1.5 block text-[14px] text-muted">
        {t.answered === 0 ? `${t.total} ta savol, hali boshlanmagan` : `${t.total} ta savoldan ${t.mastered} tasi${t.accuracy !== null ? `, aniqlik ${t.accuracy}%` : ""}`}
      </span>
    </button>
  );
}

/** Davr: bosilganda mavzulari ochiladi (bitta davrda 100 dan ortiq mavzu bo‘lishi mumkin) */
function Period({ g }: { g: Progress["periods"][number] }) {
  const [show, setShow] = useState(false);
  // Avval boshlanganlari, keyin qolganlari
  const topics = [...g.topics].sort((a, b) => Number(b.answered > 0) - Number(a.answered > 0));
  return (
    <Tile className="px-4">
      <button type="button" aria-expanded={show} onClick={() => { haptic.select(); setShow(!show); }} className="block w-full py-3.5 text-left">
        <span className="flex items-center gap-3">
          <span className="min-w-0 flex-1 text-[17.5px] font-extrabold leading-snug">{g.name}</span>
          <b className="text-[17px] font-extrabold tabular-nums">{g.percent}%</b>
          <ChevronRight size={20} className={cx("text-muted transition-transform duration-300", show && "rotate-90")} />
        </span>
        <Bar value={g.percent / 100} tone="green" className="mt-2.5" />
        <span className="mt-2 block text-[14.5px] text-muted">{g.topics.length} mavzu, {g.topics.filter((t) => t.answered > 0).length} tasi boshlangan</span>
      </button>
      {show && <div className="border-t-2 border-line pb-1">{topics.map((t) => <TopicRow key={t.id} t={t} />)}</div>}
    </Tile>
  );
}

export function ProgressPage() {
  const { data, error } = useApi<Progress>("/progress");
  if (!data) return <Page title="O‘zlashtirish" art="target">{error ? <p className="py-8 text-center text-muted">{error}</p> : <Loading />}</Page>;
  return (
    <Page title="O‘zlashtirish" sub={`${data.total} ta savoldan ${data.mastered} tasiga oxirgi javobingiz to‘g‘ri`} art="target">
      <div className="flex justify-center py-2">
        <ProgressRing value={data.overall / 100} size={168} stroke={18} tone={data.overall >= 80 ? "#16b469" : "#ffc71f"}>
          <div><div className="text-[42px] font-black leading-none tabular-nums"><CountUp value={data.overall} />%</div><div className="mt-1 text-[15px] text-muted">umumiy</div></div>
        </ProgressRing>
      </div>
      {data.weak.length > 0 && (
        <>
          <Head className="mt-6">Zaif mavzular</Head>
          <p className="mt-1 px-1 text-[15px] text-muted">Aniqlik 70% dan past. Shu yerdan boshlang.</p>
          <div className="mt-3.5 grid gap-3">
            {data.weak.map((w) => <Row key={w.id} icon={<Art name="target" size={44} />} title={w.name} right={<Tag tone="red">{w.accuracy}%</Tag>} onClick={() => open(w.id)} />)}
          </div>
        </>
      )}
      <Head className="mt-8">Davrlar</Head>
      <div className="mt-3.5 grid gap-3">{data.periods.map((g) => <Period key={g.id} g={g} />)}</div>
    </Page>
  );
}
