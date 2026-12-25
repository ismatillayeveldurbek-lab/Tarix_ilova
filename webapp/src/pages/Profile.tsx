import { useState } from "react";
import { Check } from "../components/Icons";
import { Art, Bar, Btn, Head, LevelBadge, Page, Row, Tag, Tile, cx, fmt, go } from "../components/kit";
import { Segmented, Switch, toast } from "../components/ui";
import { api } from "../lib/api";
import { cupOf } from "../lib/art";
import { useStore } from "../lib/store";
import { confirmDialog, haptic } from "../lib/telegram";
import { setThemePref, useThemePref } from "../lib/theme";
import { useApi } from "../lib/useApi";

const DAYS = ["Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"];
type Me = { today: { xp: number; xp_by_source: { source: string; label: string; xp: number }[] } };

export function ProfilePage() {
  const { home, reload, setHome } = useStore();
  const pref = useThemePref();
  const [saving, setSaving] = useState(false);
  const { data: me } = useApi<Me>("/v1/me");
  if (!home) return null;
  const u = home.user;
  const accuracy = home.totals.answers ? Math.round((home.totals.correct / home.totals.answers) * 100) : 0;
  const full = u.freezes >= u.freeze_max;

  async function update(patch: Partial<{ reminder_enabled: boolean; reminder_time: string }>) {
    if (!home) return;
    setHome({ ...home, user: { ...home.user, ...patch } }); // darhol ko‘rsatamiz
    setSaving(true);
    try {
      await api("/me", { method: "PATCH", body: patch });
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      await reload();
      setSaving(false);
    }
  }

  async function buyFreeze() {
    if (!(await confirmDialog(`Seriya himoyasi ${u.freeze_cost} olmos turadi. Olasizmi?`))) return;
    setSaving(true);
    try {
      await api("/freeze", { method: "POST" });
      haptic.success();
      toast("Seriya himoyasi olindi", "success");
      await reload();
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setSaving(false);
    }
  }

  return (
    <Page head={
      <div className="flex items-center gap-4 pt-1">
        <LevelBadge level={u.level.level} percent={u.level.percent} size={88} />
        <div className="min-w-0 flex-1">
          <h1 className="text-[26px] font-black leading-[1.12] tracking-[-.3px] [overflow-wrap:anywhere]">{u.name}</h1>
          <p className="mt-1 text-[16px] font-medium leading-snug">Keyingi darajaga {fmt(u.level.left)} XP</p>
        </div>
      </div>
    }>
      <div className="grid grid-cols-3 gap-2.5">
        {([["flame", u.streak, "kun seriya"], ["gem", u.gems, "olmos"], [cupOf(home.league.tier), home.week.xp, "haftalik XP"]] as const).map(([a, v, l]) => (
          <Tile key={l} className="px-1 pb-3 pt-2.5 text-center">
            <Art name={a} className="mx-auto h-[46px] w-[46px]" />
            <div className="mt-1 text-[22px] font-extrabold leading-tight tabular-nums">{fmt(v)}</div>
            <div className="text-[14px] text-muted">{l}</div>
          </Tile>
        ))}
      </div>

      <Tile className="mt-3.5 p-4">
        <div className="flex justify-between">
          {home.week.days.map((d, i) => {
            const today = i === home.week.days.length - 1;
            return (
              <div key={d.date} className="flex flex-col items-center gap-1.5">
                <span className={cx("text-[14px]", today ? "font-extrabold" : "font-medium text-muted")}>{DAYS[d.weekday]}</span>
                <span className={cx("grid h-9 w-9 place-items-center rounded-[12px]", d.active ? "bg-gold text-gold-ink shadow-[inset_0_-3px_0_#d18a00]" : "bg-sheet",
                  today && !d.active && "outline-2 outline-dashed outline-[#ffc71f]")}>
                  {d.active && <Check size={19} />}
                </span>
              </div>
            );
          })}
        </div>
        <p className="mt-3.5 text-[15px] text-muted">Eng uzun seriya {u.streak_best} kun. Jami {fmt(home.totals.answers)} ta javob, aniqlik {accuracy}%.</p>
      </Tile>

      <Head className="mt-8">Seriya himoyasi</Head>
      <Tile className="mt-3.5 p-4">
        <div className="flex items-center gap-3">
          <Art name="shield" size={54} />
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2 text-[17px] font-extrabold">Himoya <Tag tone={u.freezes ? "green" : undefined}>{u.freezes}/{u.freeze_max}</Tag></div>
            <p className="mt-0.5 text-[15px] leading-snug text-muted">Bir kun mashq qilmasangiz, seriyangiz uzilmaydi.</p>
          </div>
        </div>
        {!full && (
          <Btn small className="mb-1 mt-3.5" disabled={saving || u.gems < u.freeze_cost} onClick={buyFreeze}>
            {u.gems < u.freeze_cost ? `Yana ${u.freeze_cost - u.gems} olmos kerak` : <>Olish <Art name="gem" size={26} />{u.freeze_cost}</>}
          </Btn>
        )}
      </Tile>

      {me && me.today.xp_by_source.length > 0 && (
        <>
          <Head className="mt-8" right={`+${me.today.xp} XP`}>Bugun</Head>
          <Tile className="mt-3.5 px-4 py-2">
            {me.today.xp_by_source.map((x) => (
              <div key={x.source} className="flex justify-between border-line py-2 text-[16px] [&+&]:border-t"><span>{x.label}</span><b className="font-extrabold tabular-nums">+{x.xp}</b></div>
            ))}
          </Tile>
        </>
      )}

      <div className="mt-8 grid gap-3">
        <Row icon={<Art name="target" size={48} />} title="O‘zlashtirish" onClick={() => go("/progress")}
          sub={<><span>Mavzular bo‘yicha {home.mastery}%</span><Bar thin tone="green" value={home.mastery / 100} className="mt-1.5" /></>} />
        <Row icon={<Art name="gift" size={48} />} title="Do‘stlarni taklif qilish" sub="Har faol do‘st uchun bonus XP" onClick={() => go("/invite")} />
      </div>

      <Head className="mt-8">Sozlamalar</Head>
      <Tile className="mt-3.5 p-4">
        <div className="mb-2.5 text-[16.5px] font-bold">Ko‘rinish</div>
        <Segmented value={pref} onChange={(v) => { haptic.select(); setThemePref(v); }}
          options={[{ value: "auto", label: "Telegram" }, { value: "kun", label: "Kunduzgi" }, { value: "tun", label: "Tungi" }]} />
        <div className="mt-4 flex min-h-11 items-center gap-3 border-t border-line pt-4">
          <div className="min-w-0 flex-1">
            <div className="text-[16.5px] font-bold">Kunlik eslatma</div>
            <div className="text-[15px] text-muted">Bot sizga xabar yuboradi</div>
          </div>
          <Switch label="Kunlik eslatma" on={u.reminder_enabled} onChange={(v) => { haptic.select(); void update({ reminder_enabled: v }); }} />
        </div>
        {u.reminder_enabled && (
          <label className="mt-3 flex min-h-11 items-center justify-between gap-3">
            <span className="text-[16.5px] font-bold">Vaqti</span>
            <input type="time" value={u.reminder_time} disabled={saving} onChange={(e) => e.target.value && update({ reminder_time: e.target.value })}
              className="h-11 rounded-[14px] border-2 border-line bg-sheet px-3 text-[17px] font-bold tabular-nums outline-none focus:border-[#2f6ff2]" />
          </label>
        )}
      </Tile>

      {u.is_admin && <div className="mt-3.5"><Row icon={<Art name="lock" size={46} />} title="Admin panel" sub="Savollar, faktlar, import va e’lonlar" onClick={() => go("/admin")} /></div>}
    </Page>
  );
}
