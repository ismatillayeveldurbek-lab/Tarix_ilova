// Kunduzgi ("Orollar") va tungi ("Tungi xarita") ko‘rinish.
// Tanlov telefonda saqlanadi; "auto" bo‘lsa Telegram mavzusiga ergashadi.
import { useEffect, useSyncExternalStore } from "react";
import { tg } from "./telegram";

export type ThemePref = "auto" | "kun" | "tun";
type Header = "sky" | "quiet" | "plain";
const KEY = "tarix_theme";
let memory: ThemePref = "auto"; // localStorage yopiq bo‘lsa
let header: Header = "sky";
const listeners = new Set<() => void>();

export function themePref(): ThemePref {
  try {
    const v = localStorage.getItem(KEY);
    if (v === "kun" || v === "tun" || v === "auto") return v;
  } catch { /* ruxsat yo‘q */ }
  return memory;
}

export function isNight(): boolean {
  const pref = themePref();
  if (pref !== "auto") return pref === "tun";
  if (tg?.initData) return tg.colorScheme === "dark";
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches ?? false;
}

function paintHeader(): void {
  const css = getComputedStyle(document.documentElement);
  const get = (name: string) => css.getPropertyValue(name).trim();
  try {
    tg?.setHeaderColor?.(get(header === "plain" ? "--bg" : header === "quiet" ? "--sky-quiet-top" : "--sky-top"));
    tg?.setBackgroundColor?.(get("--bg"));
    tg?.setBottomBarColor?.(get("--panel"));
  } catch { /* eski Telegram versiyalari */ }
}

export function applyTheme(): void {
  document.documentElement.dataset.theme = isNight() ? "dark" : "light";
  paintHeader();
  listeners.forEach((f) => f());
}

export function setThemePref(pref: ThemePref): void {
  memory = pref;
  try { localStorage.setItem(KEY, pref); } catch { /* faqat shu ochilishda ishlaydi */ }
  applyTheme();
}

const subscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f); }; };
/** Komponentlar uchun: tungi rejim yoqilganmi */
export const useNight = () => useSyncExternalStore(subscribe, isNight);
export const useThemePref = () => useSyncExternalStore(subscribe, themePref);

/** Telegram oynasining yuqori chizig‘i sahifa foni bilan bir xil bo‘lsin */
export function useHeader(kind: Header): void {
  useEffect(() => {
    header = kind;
    paintHeader();
  }, [kind]);
}
