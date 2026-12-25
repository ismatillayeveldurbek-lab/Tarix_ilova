import { useEffect, useState } from "react";
import { Book, Calendar, MapPin, Scroll, Swords, User } from "../components/Icons";
import { Bar, Btn, CloseBtn, Foot, Page, Tag, Tile, WRAP, cx, go } from "../components/kit";
import { Reward } from "../components/Reward";
import { Loading, toast } from "../components/ui";
import { api } from "../lib/api";
import { goBack } from "../lib/router";
import { useStore } from "../lib/store";
import { confirmDialog, haptic } from "../lib/telegram";
import { useHeader } from "../lib/theme";
import { useHideNav } from "../lib/useHideNav";

type Front = { fact_id: string; tur: string; label: string; prompt: string; body: string; hints: string[]; davr: string | null; sinf: number | null };
type Back = { fact_id: string; answer: string; title: string; text: string; extra: string[]; sana: string; source: string; mavzu: string; iqtibos: string };
type Queue = { cards: Front[]; due: number; new_left: number };

/** Karta turi: rang va belgi (Mashq sahifasi ham ishlatadi) */
export const KIND: Record<string, { hue: string; icon: React.ReactNode }> = {
  sana: { hue: "orange", icon: <Calendar size={22} /> }, shaxs: { hue: "blue", icon: <User size={22} /> },
  atama: { hue: "violet", icon: <Book size={22} /> }, joy: { hue: "teal", icon: <MapPin size={22} /> },
  urush: { hue: "pink", icon: <Swords size={22} /> }, asar: { hue: "green", icon: <Scroll size={22} /> },
};

/** Kunlik takrorlash: karta, "Javobni ko‘rish", so‘ng "Bildim" yoki "Bilmadim" */
export function CardsPage({ tur, davr }: { tur: string; davr: string }) {
  const { reload } = useStore();
  const [queue, setQueue] = useState<Queue | null>(null);
  const [idx, setIdx] = useState(0);
  const [back, setBack] = useState<Back | null>(null);
  const [busy, setBusy] = useState(false);
  const [quote, setQuote] = useState(false);
  const [stats, setStats] = useState({ knew: 0, forgot: 0 });
  const [round, setRound] = useState(0);
  useHideNav();
  useHeader("plain");

  useEffect(() => {
    const p = new URLSearchParams({ limit: "20" });
    if (tur) p.set("tur", tur);
    if (davr) p.set("davr", davr);
    setQueue(null);
    api<Queue>(`/v1/cards?${p}`).then((q) => { setQueue(q); setIdx(0); setBack(null); })
      .catch((e) => toast(e.message, "error"));
  }, [tur, davr, round]);

  if (!queue) return <Loading />;
  const total = queue.cards.length;
  const card = queue.cards[idx];
  const answered = stats.knew + stats.forgot;

  async function run(job: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    try { await job(); } catch (e) { toast((e as Error).message, "error"); } finally { setBusy(false); }
  }
  const reveal = () => run(async () => {
    setBack(await api<Back>(`/v1/cards/${card.fact_id}/reveal`, { method: "POST" }));
    haptic.tap();
  });
  const grade = (knew: boolean) => run(async () => {
    await api(`/v1/cards/${card.fact_id}/grade`, { body: { knew } });
    if (knew) haptic.success(); else haptic.tap();
    setStats((s) => ({ knew: s.knew + (knew ? 1 : 0), forgot: s.forgot + (knew ? 0 : 1) }));
    setBack(null);
    setQuote(false);
    setIdx((i) => i + 1);
    window.scrollTo(0, 0);
  });
  async function quit() {
    if (answered === 0 || (await confirmDialog("Takrorlashni to‘xtatasizmi? Natijalar saqlangan."))) {
      void reload();
      goBack();
    }
  }
  const home = <Btn tone={answered && queue.due + queue.new_left > 0 ? "plain" : undefined} onClick={() => { void reload(); go("/", true); }}>Bosh sahifa</Btn>;

  if (!card) {
    if (!answered) {
      return (
        <Page nav={false} title="Hozircha karta yo‘q" art="cards">
          <p className="mb-6 text-[17px] leading-relaxed text-ink">
            {queue.new_left === 0 ? "Bugungi yangi kartalar tugadi. Ertaga davom etamiz." : "Bu bo‘limda takrorlash vaqti kelgan karta yo‘q."}
          </p>
          {home}
        </Page>
      );
    }
    return (
      <Reward title="Takrorlash tugadi" image="cards" party={stats.knew >= stats.forgot}
        sub={stats.forgot ? "Bilmagan kartalaringiz 10 daqiqadan keyin qaytadi." : "Hammasini bildingiz. Bu kartalar bir necha kundan keyin qaytadi."}
        gains={[{ art: "bolt", value: stats.knew, label: "bildim" }, { art: "glass", value: stats.forgot, label: "takrorga" }]}
        actions={<>
          {queue.due + queue.new_left > 0 && <Btn onClick={() => { setStats({ knew: 0, forgot: 0 }); setRound((r) => r + 1); }}>Yana davom etish</Btn>}
          {home}
        </>} />
    );
  }

  const kind = KIND[card.tur] ?? KIND.sana;
  return (
    <div className="min-h-screen">
      <div className="sticky top-0 z-10 bg-canvas">
        <div className={cx(WRAP, "flex items-center gap-2.5 px-3.5 pb-2.5 pt-[calc(var(--safe-top)+12px)]")}>
          <CloseBtn onClick={quit} />
          <Bar value={(idx + (back ? 1 : 0)) / total} tone="green" className="!h-5 flex-1 !rounded-[10px]" />
          <b className="min-w-[52px] text-right text-[16px] font-extrabold tabular-nums">{idx + 1}/{total}</b>
        </div>
      </div>

      <div className={cx(WRAP, "px-4 pt-3 pb-[calc(var(--safe-bottom)+170px)]")}>
        <Tile key={card.fact_id + (back ? "-b" : "-f")} className={cx("overflow-hidden !rounded-[26px]", back ? "animate-flip-in" : "animate-rise")}>
          <div className={cx("flex items-center gap-2.5 px-4 py-3 text-white", "hue", kind.hue, "!shadow-[inset_0_3px_0_rgba(255,255,255,.35)]")}>
            {kind.icon}
            <b className="flex-1 text-[17px] font-extrabold">{card.label}</b>
          </div>
          <div className="px-[18px] pb-5 pt-4">
            {(card.davr || card.sinf) && (
              <div className="mb-3 flex flex-wrap gap-1.5">{card.davr && <Tag>{card.davr}</Tag>}{card.sinf && <Tag>{card.sinf}-sinf</Tag>}</div>
            )}
            <div className="text-[15px] font-semibold text-muted">{card.prompt}</div>
            {card.body && <p className={cx("mt-1.5 font-bold text-ink", card.body.length > 160 ? "text-[18px] leading-[1.42]" : "text-[23px] leading-[1.28]")}>{card.body}</p>}
            {card.hints.length > 0 && (
              <ol className="mt-3 grid gap-2.5">
                {card.hints.map((h, i) => (
                  <li key={i} className="flex gap-3 rounded-2xl bg-sheet px-3.5 py-3 text-[16.5px] leading-snug">
                    <b className="font-extrabold text-muted">{i + 1}</b><span>{h}</span>
                  </li>
                ))}
              </ol>
            )}

            {back && (
              <div className="mt-5 border-t-2 border-dashed border-line pt-4">
                <div className="text-[15px] font-semibold text-success">Javob</div>
                <div className="mt-0.5 text-[26px] font-black leading-[1.15] tracking-[-.3px]">{back.answer}</div>
                {back.text && back.text !== back.answer && back.text !== card.body && <p className="mt-2.5 text-[16.5px] leading-[1.5]">{back.text}</p>}
                {back.extra.map((x) => <p key={x} className="mt-1.5 text-[15.5px] leading-snug text-muted">{x}</p>)}
                <div className="mt-4 rounded-2xl bg-sheet p-3.5 text-[15px] leading-snug">
                  <span className="font-semibold">{back.source}</span>{back.mavzu && <span className="text-muted">. {back.mavzu}</span>}
                  {back.iqtibos && (
                    <button type="button" onClick={() => setQuote(!quote)} aria-expanded={quote} className="-mb-2 block min-h-11 text-[15px] font-bold text-link">
                      {quote ? "Iqtibosni yashirish" : "Darslikdan iqtibos"}
                    </button>
                  )}
                  {quote && <p className="mt-1 text-[15.5px] leading-relaxed">«{back.iqtibos.replace(/^[«"“]+|[»"”]+$/g, "")}»</p>}
                </div>
              </div>
            )}
          </div>
        </Tile>
        {!back && <p className="mt-6 text-center text-[15px] text-muted">Avval o‘zingiz eslang, keyin javobni oching</p>}
      </div>

      <Foot>
        {!back ? <Btn disabled={busy} onClick={reveal}>Javobni ko‘rish</Btn> : (
          <div className="grid grid-cols-2 gap-3">
            <Btn tone="red" disabled={busy} onClick={() => grade(false)} className="!flex-col !gap-0">Bilmadim<span className="text-[14px] font-medium">10 daqiqada qaytadi</span></Btn>
            <Btn tone="green" disabled={busy} onClick={() => grade(true)} className="!flex-col !gap-0">Bildim<span className="text-[14px] font-medium">keyinroq qaytadi</span></Btn>
          </div>
        )}
      </Foot>
    </div>
  );
}
