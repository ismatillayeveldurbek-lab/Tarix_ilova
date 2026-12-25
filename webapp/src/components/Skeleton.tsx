import { Art, Sky } from "./kit";

/** Birinchi ochilish: osmondagi orol va yuklanish chizig‘i */
export function Splash() {
  return (
    <div className="grid min-h-screen place-items-center" aria-busy aria-label="Yuklanmoqda">
      <Sky />
      <div className="relative z-[1] flex flex-col items-center text-white">
        <Art name="registon" className="isl" />
        <div className="shade" />
        <div className="mt-6 text-[34px] font-black leading-none tracking-[-.4px]">Tarix</div>
        <div className="bar3 mt-5 w-[180px]"><i className="!w-full origin-left animate-[load_1.6s_ease-out_both]" /></div>
      </div>
    </div>
  );
}
