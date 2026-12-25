import type { ArtName } from "../lib/art";
import { navigate } from "../lib/router";
import { haptic } from "../lib/telegram";
import { useNight } from "../lib/theme";
import { Art, cx } from "./kit";

export const TABS = ["/", "/mashq", "/oldin", "/rating"];

/** Pastki menyu: 3D rasmlar, tanlangani ko‘tarilib turadi */
export function BottomNav({ active }: { active: string | null }) {
  const night = useNight();
  const items: [string, ArtName, string][] = [
    ["/", night ? "ziggurat" : "registon", "Bosh"], ["/mashq", "book", "Mashq"], ["/oldin", "glass", "O‘yin"], ["/rating", "cup", "Liga"],
  ];
  return (
    <nav aria-label="Bo‘limlar" className="app-nav fixed inset-x-0 bottom-0 z-30 bg-panel shadow-[0_-3px_0_var(--edge)]">
      <div className="mx-auto flex max-w-[560px] gap-1 px-2.5 pb-[calc(var(--safe-bottom)+10px)] pt-2">
        {items.map(([path, art, label]) => {
          const on = active === path;
          return (
            <button key={path} type="button" aria-current={on ? "page" : undefined}
              onClick={() => { haptic.select(); if (!on) navigate(path, true); else window.scrollTo({ top: 0, behavior: "smooth" }); }}
              className={cx("flex h-[60px] flex-1 flex-col items-center justify-end rounded-[18px] pb-1.5 text-[13px] transition-colors",
                on ? "bg-sheet font-extrabold text-ink" : "font-semibold text-muted")}>
              <Art name={art} className={cx("mb-px h-9 w-9 transition-transform duration-300 ease-[cubic-bezier(.3,1.7,.5,1)]", on && "-translate-y-[7px] scale-[1.24]")} />
              {label}
            </button>
          );
        })}
      </div>
    </nav>
  );
}
