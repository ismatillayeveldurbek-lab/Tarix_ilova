// Umumiy qismlar: 3D rasm, plitka, hajmli tugma, chiziq, yuqori qator, sahifa qolipi.
import type { CSSProperties, ReactNode } from "react";
import { art, type ArtName } from "../lib/art";
import { navigate } from "../lib/router";
import { useStore } from "../lib/store";
import { haptic } from "../lib/telegram";
import { useHeader } from "../lib/theme";
import { ChevronRight, Close } from "./Icons";

export const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(" ");
/** 3840 -> "3 840" */
export const fmt = (n: number) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0");
export const go = (to: string, replace = false) => { haptic.tap(); navigate(to, replace); };
/** Sahifa kengligi: telefonda to‘liq, kompyuterda o‘rtada */
export const WRAP = "mx-auto w-full max-w-[560px]";

export function Art({ name, size, className, style }: { name: ArtName; size?: number; className?: string; style?: CSSProperties }) {
  return <img src={art(name)} alt="" draggable={false} className={cx("block object-contain", !!size && "shrink-0", className)}
    style={size ? { width: size, height: size, ...style } : style} />;
}

export function Tile({ children, className, onClick, style }: { children: ReactNode; className?: string; onClick?: () => void; style?: CSSProperties }) {
  if (!onClick) return <div className={cx("tile3", className)} style={style}>{children}</div>;
  return <button type="button" onClick={onClick} className={cx("tile3 press block w-full text-left", className)} style={style}>{children}</button>;
}

export function Btn({ children, onClick, disabled, tone, small, className }: {
  children: ReactNode; onClick?: () => void; disabled?: boolean; tone?: "blue" | "green" | "red" | "plain"; small?: boolean; className?: string;
}) {
  return <button type="button" onClick={onClick} disabled={disabled} className={cx("btn3", tone, small && "sm", className)}>{children}</button>;
}

export function Bar({ value, tone, thin, className }: { value: number; tone?: "green" | "blue" | "red"; thin?: boolean; className?: string }) {
  const pct = Math.max(0, Math.min(1, value)) * 100;
  return <div className={cx("bar3", tone, thin && "thin", className)}><i style={{ width: `${pct && Math.max(pct, 4)}%` }} /></div>;
}

/** Yumaloq ko‘rsatkich: rasm va raqam */
export function Chip({ art: name, children, onClick, label, className }: { art: ArtName; children: ReactNode; onClick?: () => void; label?: string; className?: string }) {
  const cls = cx("tile3 flex h-11 items-center gap-1.5 !rounded-full py-0 pl-1.5 pr-3.5 text-[17px] font-extrabold tabular-nums", className);
  const body = <><Art name={name} size={32} />{children}</>;
  return onClick
    ? <button type="button" onClick={onClick} aria-label={label} className={cx(cls, "press")}>{body}</button>
    : <div className={cls} aria-label={label}>{body}</div>;
}

/** Kichik belgi */
export function Tag({ children, tone }: { children: ReactNode; tone?: "green" | "red" | "gold" | "blue" }) {
  const tones = {
    green: "bg-success-soft text-success", red: "bg-danger-soft text-danger",
    gold: "bg-gold text-gold-ink", blue: "bg-link-soft text-link",
  };
  return <span className={cx("inline-flex items-center gap-1 whitespace-nowrap rounded-[10px] px-2.5 py-1 text-[13px] font-semibold", tone ? tones[tone] : "bg-sheet text-muted")}>{children}</span>;
}

export function Head({ children, right, className }: { children: ReactNode; right?: ReactNode; className?: string }) {
  return (
    <div className={cx("flex items-center justify-between gap-3 px-1", className)}>
      <h2 className="text-[21px] font-extrabold leading-tight tracking-[-.2px] text-ink">{children}</h2>
      {right && <div className="text-[15px] font-semibold text-muted">{right}</div>}
    </div>
  );
}

/** Ro‘yxat qatori: rasm yoki belgi, sarlavha, izoh */
export function Row({ icon, title, sub, right, onClick, disabled }: {
  icon?: ReactNode; title: ReactNode; sub?: ReactNode; right?: ReactNode; onClick?: () => void; disabled?: boolean;
}) {
  const body = (
    <>
      {icon}
      <span className="min-w-0 flex-1">
        <span className="block text-[16.5px] font-bold leading-snug text-ink">{title}</span>
        {sub && <span className="mt-0.5 block text-[14.5px] leading-snug text-muted">{sub}</span>}
      </span>
      {right}
      {onClick && !disabled && <ChevronRight size={20} className="shrink-0 text-muted" />}
    </>
  );
  const cls = "tile3 flex min-h-[68px] w-full items-center gap-3 px-3.5 py-3 text-left";
  return onClick && !disabled
    ? <button type="button" onClick={onClick} className={cx(cls, "press")}>{body}</button>
    : <div className={cx(cls, disabled && "opacity-60")}>{body}</div>;
}

const HUES = ["#d94a14", "#0f7f4e", "#2566f0", "#c22d68", "#5a45ea", "#0a7484", "#8a5a34"];
/** Ism bosh harfi, rang ismga qarab */
export function Initials({ name, size = 42 }: { name: string; size?: number }) {
  const n = [...name].reduce((s, ch) => (s * 31 + ch.charCodeAt(0)) >>> 0, 7);
  return (
    <span className="grid shrink-0 place-items-center font-extrabold text-white"
      style={{ width: size, height: size, borderRadius: size * .34, fontSize: size * .45, background: HUES[n % HUES.length], boxShadow: "inset 0 -3px 0 rgba(0,0,0,.18), inset 0 2px 0 rgba(255,255,255,.3)" }}>
      {(name.trim()[0] ?? "?").toUpperCase()}
    </span>
  );
}

/** quiet — ichki sahifalar: bulutlar pastda turadi, oq matn ustiga tushmaydi. corner — o‘ng burchakda rasm bor, bulut uning orqasida */
export function Sky({ quiet, corner, children }: { quiet?: boolean; corner?: boolean; children?: ReactNode }) {
  useHeader(quiet ? "quiet" : "sky");
  return (
    <div className={cx("sky3", quiet && "quiet")} aria-hidden>
      <div className="stars" />
      <img src={art("cloud")} alt="" className="cl" style={{ width: 150, left: -50, top: quiet ? "80%" : "9%" }} />
      <img src={art("cloud")} alt="" className="cl" style={{ width: 120, right: -34, top: corner ? 44 : quiet ? "89%" : "29%" }} />
      {children}
    </div>
  );
}

export function LevelBadge({ level, percent, size = 52 }: { level: number; percent: number; size?: number }) {
  return (
    <span className="grid shrink-0 place-items-center rounded-full" style={{ width: size, height: size, background: `conic-gradient(#ffc71f 0 ${percent}%, rgba(255,255,255,.38) 0)` }}>
      <span className="grid place-items-center rounded-full bg-[#2566f0] font-black text-white shadow-[inset_0_-4px_0_#1746b4] [[data-theme=dark]_&]:bg-[#6d5bff] [[data-theme=dark]_&]:shadow-[inset_0_-4px_0_#4433c4]"
        style={{ width: size * .81, height: size * .81, fontSize: size * .38 }}>{level}</span>
    </span>
  );
}

/** Yuqori qator: daraja (profilga), seriya va olmos */
export function TopBar() {
  const { home } = useStore();
  if (!home) return null;
  const { level, streak, gems } = home.user;
  return (
    <div className={cx(WRAP, "relative z-10 flex items-center gap-2 px-3.5 pb-2 pt-[calc(var(--safe-top)+14px)]")}>
      <button type="button" onClick={() => go("/profile")} aria-label={`${level.level}-daraja. Profilni ochish`} className="press mr-auto rounded-full">
        <LevelBadge level={level.level} percent={level.percent} />
      </button>
      <Chip art="flame" onClick={() => go("/profile")} label={`Seriya: ${streak} kun`} className={streak ? undefined : "[&_img]:opacity-55 [&_img]:grayscale"}>{streak}</Chip>
      <Chip art="gem" onClick={() => go("/profile")} label={`${gems} olmos`}>{fmt(gems)}</Chip>
    </div>
  );
}

/** Osmon + sarlavha + pastdan chiqqan varaq. Bosh sahifadan boshqa hamma bo‘lim shu qolipda */
export function Page({ title, sub, art: name, head, children, nav = true, sheet = true }: {
  title?: ReactNode; sub?: ReactNode; art?: ArtName; head?: ReactNode; children: ReactNode; nav?: boolean; sheet?: boolean;
}) {
  return (
    <div className="relative flex min-h-screen flex-col">
      <Sky quiet corner={!!name} />
      <div className={cx(WRAP, "relative z-[1] px-5 pb-5 pt-[calc(var(--safe-top)+18px)] text-white")}>
        {title && (
          <div className="flex min-h-[72px] items-center gap-3">
            <div className="min-w-0 flex-1">
              <h1 className="text-[31px] font-black leading-[1.08] tracking-[-.4px]">{title}</h1>
              {sub && <p className="mt-1.5 text-[16px] font-medium leading-snug">{sub}</p>}
            </div>
            {name && <Art name={name} size={84} className="animate-pop" />}
          </div>
        )}
        {head}
      </div>
      <div className={cx(WRAP, "relative z-[1] flex-1 px-4", sheet && "rounded-t-[30px] bg-sheet pt-5",
        nav ? "pb-[calc(var(--nav)+26px)]" : "pb-[calc(var(--safe-bottom)+28px)]")}>
        {children}
      </div>
    </div>
  );
}

export function CloseBtn({ onClick, label = "Yopish" }: { onClick: () => void; label?: string }) {
  return (
    <button type="button" onClick={onClick} aria-label={label} className="tile3 press grid h-11 w-11 shrink-0 place-items-center !rounded-[14px]">
      <Close size={22} />
    </button>
  );
}

/** Pastga yopishgan tugmalar joyi */
export function Foot({ children }: { children: ReactNode }) {
  return (
    <div className="fixed inset-x-0 bottom-0 z-20 bg-panel shadow-[0_-3px_0_var(--edge)]">
      <div className={cx(WRAP, "px-4 pb-[calc(var(--safe-bottom)+18px)] pt-3.5")}>{children}</div>
    </div>
  );
}
