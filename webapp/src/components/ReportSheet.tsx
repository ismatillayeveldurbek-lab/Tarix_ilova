import { useState } from "react";
import { api } from "../lib/api";
import { Btn, cx } from "./kit";
import { Sheet, toast } from "./ui";

const QUICK = ["To‘g‘ri javob noto‘g‘ri belgilangan", "Savol matnida xato bor", "Izoh noto‘g‘ri", "Variantlarda xato bor"];

/** "Savolda xato bor" oynasi */
export function ReportSheet({ questionId, onClose }: { questionId: number; onClose: () => void }) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);

  async function send() {
    setBusy(true);
    try {
      await api("/reports", { body: { question_id: questionId, comment: text.trim() } });
      toast("Rahmat! Xabaringiz adminlarga yuborildi", "success");
      onClose();
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Sheet onClose={onClose}>
      <h2 className="text-[23px] font-extrabold text-ink">Savolda nima xato?</h2>
      <div className="mt-4 grid gap-3">
        {QUICK.map((q) => (
          <button key={q} type="button" onClick={() => setText(q)} aria-pressed={text === q}
            className={cx("tile3 press opt3 !min-h-[52px] !text-[16px]", text === q && "sel")}>{q}</button>
        ))}
      </div>
      <textarea className="textarea mt-4" placeholder="Yoki o‘zingiz yozing" aria-label="Xato haqida izoh" value={text} onChange={(e) => setText(e.target.value)} maxLength={2000} />
      <Btn className="mt-4" disabled={!text.trim() || busy} onClick={send}>Yuborish</Btn>
    </Sheet>
  );
}
