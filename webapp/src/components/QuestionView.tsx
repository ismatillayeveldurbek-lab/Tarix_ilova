import { useState } from "react";
import type { Question } from "../lib/types";
import { Check, Cross } from "./Icons";
import { cx } from "./kit";

/** Savol matni va variantlar. Mashq ham, imtihon ham shundan foydalanadi. */
export function QuestionView({ q, selected, correct, locked, onSelect, small }: {
  q: Question; selected: string | null; correct?: string | null; locked?: boolean; onSelect: (key: string) => void; small?: boolean;
}) {
  // "Kim men?" kabi savollar: birinchi qator — savol, qolgani — belgilar
  const [head, ...facts] = q.text.split("\n").map((x) => x.trim()).filter(Boolean);
  return (
    <div data-q={q.id}>
      {/* Vaqt so‘raladigan savolda server mavzu va davrni yubormaydi */}
      {q.topic && <p className="mb-2 text-[15px] font-semibold text-muted">{q.topic}</p>}
      <h1 className={cx("font-extrabold tracking-[-.2px] text-ink",
        small ? "text-[19px] leading-[1.3]" : head.length > 150 ? "text-[20px] leading-[1.32]" : "text-[25px] leading-[1.22]")}>{head}</h1>
      {facts.length > 0 && (
        <div className={cx("mt-3 grid gap-2 leading-[1.38] text-ink", small ? "text-[16px]" : "text-[18px]")}>
          {facts.map((f, i) => {
            const item = f.replace(/^[—–-]\s*/, "");
            return item === f ? <p key={i}>{f}</p>
              : <p key={i} className="flex gap-2.5"><i className="mt-[.5em] h-2 w-2 shrink-0 rounded-full bg-gold" aria-hidden />{item}</p>;
          })}
        </div>
      )}
      {q.image && <QuestionImage src={q.image} />}
      <div className={cx("grid gap-3.5", small ? "mt-4" : "mt-6")}>
        {q.options.map((o, i) => {
          const right = !!correct && o.key === correct;
          const wrong = !!correct && o.key === selected && !right;
          return (
            <button key={o.key} type="button" disabled={locked} data-ok={right || undefined}
              onClick={() => onSelect(o.key)} aria-pressed={o.key === selected}
              className={cx("tile3 opt3", !locked && "press", !correct && o.key === selected && "sel",
                right && "ok", wrong && "no animate-shake", correct && !right && !wrong && "off")}>
              <i>{right ? <Check size={20} /> : wrong ? <Cross size={20} /> : "ABCD"[i]}</i>
              <span className="min-w-0 flex-1">{o.text}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

/** Savol rasmi: bosilsa to‘liq ekranda ochiladi */
function QuestionImage({ src }: { src: string }) {
  const [zoom, setZoom] = useState(false);
  const [failed, setFailed] = useState(false);
  if (failed) return null;
  return (
    <>
      <button type="button" onClick={() => setZoom(true)} aria-label="Rasmni kattalashtirish" className="tile3 press mt-4 block w-full overflow-hidden p-2">
        <img src={src} alt="Savolga oid rasm" loading="lazy" onError={() => setFailed(true)} className="mx-auto max-h-[260px] w-auto rounded-[14px] object-contain" />
      </button>
      {zoom && (
        <button type="button" aria-label="Rasmni yopish" className="fixed inset-0 z-50 grid w-full animate-fade place-items-center bg-black/85 p-4" onClick={() => setZoom(false)}>
          <img src={src} alt="Savolga oid rasm" className="max-h-full max-w-full rounded-xl" />
        </button>
      )}
    </>
  );
}
