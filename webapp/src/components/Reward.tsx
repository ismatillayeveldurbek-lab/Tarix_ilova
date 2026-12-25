import { useState, type ReactNode } from "react";
import type { ArtName } from "../lib/art";
import { haptic } from "../lib/telegram";
import { CountUp } from "./CountUp";
import { Art, Btn, Sky, Tile, WRAP, cx } from "./kit";
import { Confetti } from "./motion";

export type Gain = { art: ArtName; value: number; prefix?: string; suffix?: string; label: string };

/** Yakun ekrani. closed bo‘lsa avval yopiq sandiq chiqadi, bosilganda ochilib mukofotlar sochiladi. */
export function Reward({ title, sub, closed, closedTitle = "Mukofot sandig‘i", closedSub, image, gains, party, extra, actions, below, onOpen }: {
  title: ReactNode; sub?: ReactNode; closed?: boolean; closedTitle?: string; closedSub?: ReactNode;
  image?: ArtName; gains: Gain[]; party?: boolean; extra?: ReactNode; actions: ReactNode; below?: ReactNode;
  /** Kunlik sandiq: serverdan mukofotni olib keladi, false bo‘lsa ochilmaydi */
  onOpen?: () => Promise<boolean>;
}) {
  const [open, setOpen] = useState(!closed);
  const [busy, setBusy] = useState(false);

  async function reveal() {
    if (busy) return;
    setBusy(true);
    const ok = onOpen ? await onOpen() : true;
    setBusy(false);
    if (!ok) return;
    haptic.success();
    setOpen(true);
  }

  return (
    <div className="relative flex min-h-screen flex-col">
      <Sky quiet>{open && party && <div className="rays" />}</Sky>
      <div key={open ? "o" : "y"} className={cx(WRAP, "relative z-[1] flex flex-1 flex-col items-center justify-center px-[18px] pb-[calc(var(--safe-bottom)+24px)] pt-[calc(var(--safe-top)+24px)] text-center text-white")}>
        {!open ? (
          <>
            <h1 className="text-[33px] font-black leading-[1.08] tracking-[-.4px]">{closedTitle}</h1>
            {closedSub && <p className="mt-2 text-[17px] font-medium">{closedSub}</p>}
            <button type="button" onClick={reveal} aria-label="Sandiqni ochish" className="mt-5 w-[min(270px,68vw,38vh)] animate-wob">
              <Art name="chest" className="w-full" />
            </button>
            <div className="shade -mt-2 mb-8" />
            <Btn onClick={reveal} disabled={busy}>Ochish</Btn>
          </>
        ) : (
          <>
            {party && <Confetti pieces={54} />}
            <h1 className="text-[33px] font-black leading-[1.08] tracking-[-.4px]">{title}</h1>
            {sub && <p className="mt-2 max-w-[340px] text-[17px] font-medium leading-snug">{sub}</p>}
            <div className="mb-4 mt-4 w-[min(210px,54vw,27vh)] animate-open">
              <Art name={closed ? "chest_open" : image ?? "bolt"} className="mx-auto max-h-[27vh] w-full" />
            </div>
            <div className={cx("grid w-full gap-2.5", !gains.length && "hidden")} style={{ gridTemplateColumns: `repeat(${gains.length}, minmax(0,1fr))` }}>
              {gains.map((g, i) => (
                <Tile key={g.label} className="animate-pop px-1 pb-3.5 pt-2.5 text-center" style={{ animationDelay: `${.2 + i * .13}s` }}>
                  <Art name={g.art} className="mx-auto h-[50px] w-[50px]" />
                  <div className="mt-1 text-[23px] font-extrabold leading-tight tabular-nums">{g.prefix}<CountUp value={g.value} />{g.suffix}</div>
                  <div className="text-[14px] text-muted">{g.label}</div>
                </Tile>
              ))}
            </div>
            {extra && <div className="mt-4 w-full">{extra}</div>}
            <div className="mt-6 grid w-full gap-3.5">{actions}</div>
          </>
        )}
      </div>
      {open && below && <div className={cx(WRAP, "relative z-[1] rounded-t-[30px] bg-sheet px-4 pb-[calc(var(--safe-bottom)+28px)] pt-6 text-ink")}>{below}</div>}
    </div>
  );
}
