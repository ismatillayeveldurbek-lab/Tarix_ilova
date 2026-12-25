import type { ArtName } from "../lib/art";
import type { Home, Quests } from "../lib/types";
import { Art, Bar, Btn, Head, Row, Tile, cx, go } from "./kit";

const QUEST: Record<string, { art: ArtName; to: string }> = {
  savol: { art: "bolt", to: "/lesson?mode=daily" }, oyin: { art: "glass", to: "/oldin" }, karta: { art: "cards", to: "/cards" },
};
export const MONTHS = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"];

/** Kunlik uchta vazifa va sandiq. Bajarilishini server hisoblaydi */
export function DailyQuests({ quests }: { quests: Quests }) {
  const { items, chest } = quests;
  return (
    <section>
      <div className="flex items-center gap-3 px-1">
        <div className="min-w-0 flex-1">
          <h2 className="text-[22px] font-extrabold leading-tight tracking-[-.2px] text-ink">Kunlik vazifalar</h2>
          <p className="mt-0.5 text-[15px] text-muted">
            {chest.opened ? "Bugungi sandiq ochildi. Ertaga yangisi keladi" : chest.ready ? "Hammasi bajarildi, sandiq sizniki"
              : `Sandiqda ${chest.gems} olmos va ${chest.xp} XP`}
          </p>
        </div>
        <Art name={chest.opened ? "chest_open" : "chest"} size={64} className={chest.ready && !chest.opened ? "animate-wob" : undefined} />
      </div>
      {chest.ready && !chest.opened && <Btn className="mt-3.5" onClick={() => go("/sandiq")}>Sandiqni ochish</Btn>}
      <div className="mt-3.5 grid gap-3">
        {items.map((q) => {
          const full = q.done >= q.goal;
          return (
            <Tile key={q.key} onClick={full ? undefined : () => go(QUEST[q.key].to)} className="!flex items-center gap-3 px-3.5 py-3">
              <Art name={QUEST[q.key].art} size={46} />
              <span className="min-w-0 flex-1">
                <span className="mb-1.5 block text-[16px] font-semibold leading-snug">{q.title}</span>
                <Bar value={q.done / q.goal} tone={full ? "green" : undefined} />
              </span>
              <b className="text-[17px] font-extrabold tabular-nums">{Math.min(q.done, q.goal)}/{q.goal}</b>
            </Tile>
          );
        })}
      </div>
    </section>
  );
}

/** Zaif mavzu tavsiyasi va "Tarixda bugun" */
export function TodayExtras({ home, className }: { home: Home; className?: string }) {
  const weak = home.recommendation?.kind === "weak" ? home.recommendation : null;
  const now = new Date();
  if (!weak && home.history_today.length === 0) return null;
  return (
    <section className={cx("grid gap-3.5", className)}>
      {weak && (
        <>
          <Head>Mustahkamlash kerak</Head>
          <Row icon={<Art name="target" size={46} />} title={weak.name} sub={`Bu mavzuda aniqlik ${weak.accuracy}%`} onClick={() => go(`/lesson?mode=topic&id=${weak.id}`)} />
        </>
      )}
      {home.history_today.length > 0 && (
        <>
          <Head className={weak ? "mt-3" : undefined}>Tarixda bugun</Head>
          {home.history_today.slice(0, 2).map((e, i) => (
            <Tile key={i} className="flex gap-3.5 p-3.5">
              <span className="grid h-[62px] w-[58px] shrink-0 content-center overflow-hidden rounded-[14px] bg-sheet text-center">
                <b className="text-[25px] font-black leading-none">{now.getDate()}</b>
                <span className="mt-1 text-[13px] font-semibold text-muted">{MONTHS[now.getMonth()].slice(0, 3)}</span>
              </span>
              <div className="min-w-0 flex-1">
                <div className="text-[16.5px] font-bold leading-snug">{e.year ? `${e.year}-yil: ` : ""}{e.title}</div>
                {e.text && <div className="mt-1 text-[15px] leading-relaxed text-muted">{e.text}</div>}
              </div>
            </Tile>
          ))}
        </>
      )}
    </section>
  );
}
