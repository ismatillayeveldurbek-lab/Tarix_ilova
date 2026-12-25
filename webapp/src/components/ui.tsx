import { useEffect, useState, type ReactNode } from "react";

export function Progress({ value, color, thin, onColor }: { value: number; color?: string; thin?: boolean; onColor?: boolean }) {
  const pct = Math.max(0, Math.min(100, value * 100));
  return (
    <div className={`progress ${thin ? "thin" : ""} ${onColor ? "on-color" : ""}`}>
      <i style={{ width: `${pct}%`, ...(color ? ({ "--c": color } as React.CSSProperties) : {}) }} />
    </div>
  );
}

export function Spinner() {
  return <div className="spinner" />;
}

export function Loading() {
  return <div className="loading-screen" aria-busy aria-label="Yuklanmoqda"><Spinner /></div>;
}

export function Sheet({ onClose, children }: { onClose: () => void; children: ReactNode }) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);
  return (
    <div className="fixed inset-0 z-50 flex animate-fade items-end justify-center bg-[rgba(6,16,44,.62)] sm:items-center" onClick={onClose}>
      <div onClick={(e) => e.stopPropagation()} role="dialog" aria-modal="true"
        className="max-h-[88vh] w-full max-w-[560px] animate-sheet-up overflow-y-auto rounded-t-[30px] bg-sheet px-4 pb-[calc(var(--safe-bottom)+24px)] pt-3 text-ink sm:rounded-[30px]">
        <div className="mx-auto mb-4 h-1.5 w-11 rounded-full bg-line-strong" aria-hidden />
        {children}
      </div>
    </div>
  );
}

export function Switch({ on, onChange, label }: { on: boolean; onChange: (v: boolean) => void; label?: string }) {
  return <button type="button" role="switch" aria-checked={on} aria-label={label} className={`switch ${on ? "on" : ""}`} onClick={() => onChange(!on)} />;
}

export function Segmented<T extends string | number>({ value, options, onChange }: {
  value: T; options: { value: T; label: ReactNode }[]; onChange: (v: T) => void;
}) {
  return (
    <div className="segmented">
      {options.map((o) => (
        <button type="button" key={String(o.value)} className={o.value === value ? "on" : ""} aria-pressed={o.value === value} onClick={() => onChange(o.value)}>
          {o.label}
        </button>
      ))}
    </div>
  );
}

// ---- Qisqa bildirishnomalar (toast) ----
type ToastMsg = { text: string; kind: "info" | "error" | "success"; id: number };
let pushToast: ((t: ToastMsg) => void) | null = null;
export function toast(text: string, kind: ToastMsg["kind"] = "info"): void {
  pushToast?.({ text, kind, id: Date.now() });
}
export function ToastHost() {
  const [msg, setMsg] = useState<ToastMsg | null>(null);
  useEffect(() => {
    pushToast = setMsg;
    return () => { pushToast = null; };
  }, []);
  useEffect(() => {
    if (!msg) return;
    const id = setTimeout(() => setMsg(null), 2800);
    return () => clearTimeout(id);
  }, [msg]);
  return msg ? <div key={msg.id} role="status" className={`toast ${msg.kind}`}>{msg.text}</div> : null;
}

/** Qiyinlik: uchta kichik ustun (oson / o‘rta / qiyin) */
export function Stars({ n }: { n: number }) {
  const label = ["", "Oson", "O‘rta", "Qiyin"][n] ?? "";
  return (
    <span className="chip" title={label} style={{ gap: 6 }}>
      <span style={{ display: "inline-flex", gap: 2, alignItems: "flex-end" }} aria-hidden>
        {[1, 2, 3].map((i) => (
          <span key={i} style={{ width: 3, height: 4 + i * 3, borderRadius: 1, background: i <= n ? "var(--text-2)" : "var(--border-strong)" }} />
        ))}
      </span>
      {label}
    </span>
  );
}

/** Foizga qarab rang: qizil < 40 ≤ oltin < 80 ≤ yashil */
export const levelColor = (p: number) => (p >= 80 ? "var(--success)" : p >= 40 ? "var(--accent)" : "var(--danger)");
