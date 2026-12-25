import { useState } from "react";
import { CountUp } from "../components/CountUp";
import { Check, Copy, Share } from "../components/Icons";
import { Art, Btn, Head, Initials, Page, Row, Tag, Tile, fmt } from "../components/kit";
import { Loading, toast } from "../components/ui";
import { copyText, haptic, shareLink } from "../lib/telegram";
import type { Referrals } from "../lib/types";
import { useApi } from "../lib/useApi";

const SHARE_TEXT = "Tarixdan milliy sertifikatga birga tayyorlanamiz: har kuni mashq, o‘yinlar va haftalik liga.";
const day = (iso: string) => { const d = new Date(iso); return `${String(d.getDate()).padStart(2, "0")}.${String(d.getMonth() + 1).padStart(2, "0")}.${d.getFullYear()}`; };

export function InvitePage() {
  const { data, error } = useApi<Referrals>("/referrals");
  const [copied, setCopied] = useState(false);
  if (!data) return <Page title="Do‘stlar" art="gift">{error ? <p className="py-8 text-center text-muted">{error}</p> : <Loading />}</Page>;

  async function copy() {
    if (await copyText(data!.link)) {
      haptic.success();
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } else toast("Nusxalab bo‘lmadi", "error");
  }

  return (
    <Page title="Do‘stlar bilan o‘ynang" sub={`Har faol do‘st uchun +${data.xp_inviter} XP`} art="gift">
      <Tile className="p-4">
        <div className="flex items-center gap-2 rounded-2xl bg-sheet p-1.5 pl-3.5">
          <span className="min-w-0 flex-1 truncate text-[15px] font-medium">{data.link.replace("https://", "")}</span>
          <button type="button" onClick={copy} className="press inline-flex h-11 items-center gap-1.5 rounded-xl bg-panel px-3 text-[15px] font-bold shadow-[0_3px_0_var(--edge)]">
            {copied ? <><Check size={17} />Olindi</> : <><Copy size={17} />Nusxa</>}
          </button>
        </div>
        <Btn className="mb-1 mt-4" onClick={() => { haptic.tap(); shareLink(data.link, SHARE_TEXT); }}><Share size={21} />Do‘stga yuborish</Btn>
      </Tile>

      <div className="mt-4 grid grid-cols-3 gap-2.5">
        {([["taklif", data.invited], ["faol", data.active], ["XP", data.earned_xp]] as const).map(([l, v]) => (
          <Tile key={l} className="px-1 py-3 text-center"><div className="text-[24px] font-black leading-tight tabular-nums"><CountUp value={v} /></div><div className="text-[14px] text-muted">{l}</div></Tile>
        ))}
      </div>

      <Head className="mt-8">Qanday ishlaydi</Head>
      <div className="mt-3.5 grid gap-3">
        <Row icon={<Art name="gift" size={46} />} title="Havolani do‘stingizga yuboring" />
        <Row icon={<Art name="bolt" size={46} />} title={`Do‘stingiz ${data.min_answers} ta savol yechadi`} />
        <Row icon={<Art name="cup" size={46} />} title={`Sizga +${data.xp_inviter} XP, unga +${data.xp_invited} XP`} />
      </div>

      <Head className="mt-8" right={data.friends.length ? fmt(data.friends.length) : undefined}>Do‘stlaringiz</Head>
      <div className="mt-3.5 grid gap-3">
        {data.friends.length === 0 && <p className="px-1 text-[16px] text-muted">Hali hech kim qo‘shilmadi. Birinchi havolani yuboring.</p>}
        {data.friends.map((f, i) => (
          <Row key={i} icon={<Initials name={f.name} size={44} />} title={f.name} sub={day(f.joined_at)}
            right={f.active ? <Tag tone="green">+{data.xp_inviter} XP</Tag> : <Tag>{data.min_answers} savol kutilmoqda</Tag>} />
        ))}
      </div>
    </Page>
  );
}
