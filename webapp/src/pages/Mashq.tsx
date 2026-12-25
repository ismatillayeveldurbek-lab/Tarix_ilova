import { Art, Bar, Head, Page, Row, Tag, cx, fmt, go } from "../components/kit";
import { useStore } from "../lib/store";
import type { CardsSummary, FactPath } from "../lib/types";
import { useApi } from "../lib/useApi";
import { KIND } from "./Cards";

export function MashqPage() {
  const { home } = useStore();
  const { data: path } = useApi<FactPath>("/v1/path");
  const { data: srs } = useApi<CardsSummary>("/v1/cards/summary");
  if (!home) return null;
  const cards = home.cards.due + home.cards.new_left;

  return (
    <Page title="Mashq" sub="Testlar, kartochkalar va imtihon" art="book">
      <Head>Testlar</Head>
      <div className="mt-3.5 grid gap-3">
        <Row icon={<Art name="bolt" size={48} />} title="Kunlik test" sub="10 ta savol: takrorlash va yangilari" onClick={() => go("/lesson?mode=daily")} />
        <Row icon={<Art name="target" size={48} />} title="Xatolar ustida ishlash" sub={home.due_count ? `${fmt(home.due_count)} ta savol kutmoqda` : "Hozircha xato savol yo‘q"} onClick={() => go("/lesson?mode=review")} />
        <Row icon={<Art name="cards" size={48} />} title="Aralash test" sub="Barcha davrlardan 10 ta savol" onClick={() => go("/lesson?mode=mixed")} />
        <Row icon={<Art name="swords" size={48} />} title="Sinov imtihoni" sub={home.exam ? `${home.exam.count} savol, ${home.exam.minutes} daqiqa` : "Format hali sozlanmagan"} onClick={() => go("/exam")} />
      </div>

      <Head className="mt-8" right={path ? `${fmt(path.total)} ta` : undefined}>Kartochkalar</Head>
      <div className="mt-3.5">
        <Row icon={<Art name="cards" size={48} />} title="Bugungi kartalar" onClick={() => go("/cards")}
          sub={!cards ? "Bugungi kartalar tugadi" : [home.cards.due && `${home.cards.due} ta takrorga`, home.cards.new_left && `${home.cards.new_left} ta yangi`].filter(Boolean).join(", ")} />
      </div>
      <div className="mt-3 grid grid-cols-2 gap-3">
        {(path?.sections ?? []).map((s) => {
          const st = srs?.sections[s.tur];
          const kind = KIND[s.tur];
          return (
            <button key={s.tur} type="button" onClick={() => go(`/cards?tur=${s.tur}`)} className="tile3 press p-3.5 text-left">
              <span className="flex items-center justify-between">
                <span className={cx("hue grid h-11 w-11 place-items-center rounded-[14px] !shadow-[inset_0_2px_0_rgba(255,255,255,.35),inset_0_-3px_0_rgba(0,0,0,.18)]", kind.hue)}>{kind.icon}</span>
                {st && st.due > 0 && <Tag tone="red">{st.due}</Tag>}
              </span>
              <span className="mt-2.5 block text-[17px] font-extrabold leading-tight">{s.label}</span>
              <span className="mt-0.5 block text-[14px] tabular-nums text-muted">{fmt(st?.mastered ?? 0)} / {fmt(s.total)}</span>
              <Bar thin tone="green" className="mt-2" value={st && s.total ? (st.mastered + st.learning * .3) / s.total : 0} />
            </button>
          );
        })}
        {!path && Array.from({ length: 6 }, (_, i) => <div key={i} className="tile3 h-[148px] animate-pulse" />)}
      </div>

      <Head className="mt-8" right={`${home.mastery}%`}>Davrlar</Head>
      <div className="mt-3.5 grid gap-3">
        {home.islands.map((i) => (
          <Row key={i.key} icon={<Art name={i.art} size={66} className="-my-2 -ml-1" />} onClick={() => go(`/orol?key=${i.key}`)}
            title={i.name} sub={`${i.grade}, ${i.topics} mavzu`} right={<b className="text-[17px] font-extrabold tabular-nums">{i.percent}%</b>} />
        ))}
      </div>
    </Page>
  );
}
