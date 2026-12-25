// Harakat: chiziladigan halqa, uchib chiqadigan "+XP", konfetti.
import { useEffect, useRef, useState, type ReactNode } from "react";
import { cx } from "./kit";

export const calm = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;

/** Aylana ko‘rsatkich: ochilganda 0 dan qiymatgacha chiziladi */
export function ProgressRing({ value, size = 120, stroke = 12, tone = "#ffc71f", track = "var(--track)", children }: {
  value: number; size?: number; stroke?: number; tone?: string; track?: string; children?: ReactNode;
}) {
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  const [shown, setShown] = useState(0);
  useEffect(() => {
    const id = setTimeout(() => setShown(Math.max(0, Math.min(1, value))), 120);
    return () => clearTimeout(id);
  }, [value]);
  return (
    <div className="relative shrink-0" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90" aria-hidden>
        <circle cx={size / 2} cy={size / 2} r={r} stroke={track} strokeWidth={stroke} fill="none" />
        <circle cx={size / 2} cy={size / 2} r={r} stroke={tone} strokeWidth={stroke} fill="none" strokeLinecap="round"
          strokeDasharray={c} strokeDashoffset={c * (1 - shown)} opacity={shown ? 1 : 0}
          style={{ transition: "stroke-dashoffset 1s cubic-bezier(.3,1.2,.5,1)" }} />
      </svg>
      <div className="absolute inset-0 grid place-items-center text-center">{children}</div>
    </div>
  );
}

/** "+10": bir marta yuqoriga uchib, so‘nadi */
export function FloatUp({ children, className }: { children: ReactNode; className?: string }) {
  return <span className={cx("pointer-events-none absolute animate-float-up whitespace-nowrap font-black", className)}>{children}</span>;
}

const COLORS = ["#ffc71f", "#ff5c8a", "#3edc8b", "#38b6ff", "#ffffff", "#ff8a3d"];
/** Konfetti portlashi. Bola element sifatida qo‘yiladi, otasi "relative" bo‘lsin */
export function Confetti({ pieces = 34 }: { pieces?: number }) {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = host.current;
    if (!el || calm()) return;
    for (let i = 0; i < pieces; i++) {
      const d = document.createElement("i");
      d.style.cssText = `position:absolute;width:11px;height:15px;border-radius:3px;background:${COLORS[i % COLORS.length]}`;
      el.append(d);
      const a = Math.random() * Math.PI * 2, r = 90 + Math.random() * 190;
      const x = Math.cos(a) * r, y = Math.sin(a) * r;
      d.animate([
        { transform: "none", opacity: 1 },
        { transform: `translate(${x}px,${y - 120}px) rotate(${r * 3}deg)`, opacity: 1, offset: .45, easing: "ease-in" },
        { transform: `translate(${x * 1.25}px,${y + 330}px) rotate(${r * 6}deg)`, opacity: 0 },
      ], { duration: 1300 + Math.random() * 700, easing: "cubic-bezier(.1,.8,.4,1)" }).onfinish = () => d.remove();
    }
    return () => el.replaceChildren();
  }, [pieces]);
  return <div ref={host} aria-hidden className="pointer-events-none absolute left-1/2 top-1/2 z-30 h-0 w-0" />;
}
