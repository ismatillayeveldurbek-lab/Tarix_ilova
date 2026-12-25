import { useEffect, useRef, useState } from "react";
import { fmt } from "./kit";
import { calm } from "./motion";

/** Raqam avvalgi qiymatdan yangisigacha sanab chiqadi */
export function CountUp({ value, from = 0, duration = 700 }: { value: number; from?: number; duration?: number }) {
  const [n, setN] = useState(() => (calm() ? value : from));
  const prev = useRef(from);
  useEffect(() => {
    if (calm()) { setN(value); return; }
    const a = prev.current;
    prev.current = value;
    let frame = 0;
    const start = performance.now();
    const tick = (now: number) => {
      const p = Math.min(1, (now - start) / duration);
      setN(Math.round(a + (value - a) * (1 - Math.pow(1 - p, 3))));
      if (p < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => { cancelAnimationFrame(frame); prev.current = a; };
  }, [value, duration]);
  return <>{fmt(n)}</>;
}
