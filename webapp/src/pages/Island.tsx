import { useState } from "react";
import { Check } from "../components/Icons";
import { Art, Bar, Btn, Page, Tag, cx, go } from "../components/kit";
import { Loading, Segmented } from "../components/ui";
import type { IslandDetail, IslandTopic } from "../lib/types";
import { useApi } from "../lib/useApi";
import { haptic } from "../lib/telegram";

function Topic({ t, n, next }: { t: IslandTopic; n: number; next: boolean }) {
  return (
    <button type="button" onClick={() => go(`/lesson?mode=topic&id=${t.id}`)} className="tile3 press flex w-full items-center gap-3 px-3.5 py-3 text-left">
      <span className={cx("grid h-11 w-11 shrink-0 place-items-center rounded-[14px] text-[17px] font-extrabold tabular-nums",
        t.done ? "bg-[#128a52] text-white shadow-[inset_0_-3px_0_#0a6139]" : next ? "bg-gold text-gold-ink shadow-[inset_0_-3px_0_#d18a00]" : "bg-sheet text-muted")}>
        {t.done ? <Check size={22} /> : n}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block text-[16.5px] font-bold leading-snug">{t.name}</span>
        {!t.done && t.solved > 0 && <Bar value={t.solved / t.goal} thin className="mt-2" />}
      </span>
      {t.weak ? <Tag tone="red">{t.accuracy}%</Tag> : !t.done && <b className="text-[15px] font-bold tabular-nums text-muted">{t.solved}/{t.goal}</b>}
    </button>
  );
}

/** Orol sahifasi: davr darsliklari va mavzulari */
export function IslandPage({ id }: { id: number }) {
  const { data, error } = useApi<IslandDetail>(`/islands/${id}`);
  const [book, setBook] = useState<number | null>(null);
  if (!data) return error ? <Page title="Orol topilmadi" sub={error}><Btn onClick={() => go("/", true)}>Bosh sahifa</Btn></Page> : <Page title=" "><Loading /></Page>;

  // Navbatdagi mavzu qaysi darslikda bo‘lsa, o‘sha ochiq turadi
  const withNext = data.books.findIndex((b) => b.topics.some((t) => t.id === data.next?.id));
  const at = book ?? Math.max(0, withNext);
  const topics = data.books[at]?.topics ?? [];
  return (
    <Page head={
      <div className="text-center">
        <Art name={data.art} className="mx-auto -mb-6 -mt-5 w-[min(230px,58vw)] animate-fl" />
        <h1 className="text-[30px] font-black leading-tight tracking-[-.4px]">{data.name}</h1>
        <p className="mt-1 text-[16px] font-medium">{data.grade}, {data.topics} mavzudan {data.topics_done} tasi o‘tildi</p>
        <div className="mt-3.5 flex items-center gap-3"><Bar value={data.percent / 100} className="flex-1" /><b className="text-[18px] font-extrabold tabular-nums">{data.percent}%</b></div>
      </div>
    }>
      {data.next && <Btn className="mb-5" onClick={() => go(`/lesson?mode=next&id=${data.key}`)}>{data.percent > 0 ? "Davom etish" : "Boshlash"}</Btn>}
      {data.books.length > 1 && (
        <Segmented value={at} onChange={(v) => { haptic.select(); setBook(v); }}
          options={data.books.map((b, i) => ({ value: i, label: b.title.replace(/^\d+-sinf /, "") }))} />
      )}
      {data.books.length === 0 && <p className="py-10 text-center text-[16px] text-muted">Bu davr savollari tez orada qo‘shiladi.</p>}
      <div key={at} className="stagger mt-4 grid gap-3">
        {topics.map((t, i) => <Topic key={t.id} t={t} n={i + 1} next={t.id === data.next?.id} />)}
      </div>
    </Page>
  );
}
