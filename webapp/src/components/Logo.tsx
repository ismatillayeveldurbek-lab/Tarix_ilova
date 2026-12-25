import { Art } from "./kit";

/** Belgi: Registon oroli va nom */
export function Logo() {
  return (
    <span className="inline-flex items-center gap-1.5 text-[21px] font-black tracking-[-.3px]">
      <Art name="registon" size={46} className="-my-2" />Tarix
    </span>
  );
}
