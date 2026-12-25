import { useEffect } from "react";

/** Test, imtihon va o‘yin paytida pastki menyu yashiriladi */
export function useHideNav(hide = true): void {
  useEffect(() => {
    document.body.classList.toggle("hide-nav", hide);
    return () => document.body.classList.remove("hide-nav");
  }, [hide]);
}
