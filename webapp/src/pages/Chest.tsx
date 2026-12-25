import { useState } from "react";
import { Btn, go } from "../components/kit";
import { Reward } from "../components/Reward";
import { toast } from "../components/ui";
import { api } from "../lib/api";
import { useStore } from "../lib/store";

/** Kunlik sandiq: uchala vazifa bajarilganda ochiladi */
export function ChestPage() {
  const { home, reload } = useStore();
  const [got, setGot] = useState({ gems: 0, xp: 0 });
  const [state] = useState(home!.quests.chest); // ochilgandan keyin ekran almashib qolmasin
  const home_ = <Btn onClick={() => go("/", true)}>Bosh sahifa</Btn>;

  if (!state.ready || state.opened) {
    return <Reward title={state.opened ? "Bugungi sandiq ochilgan" : "Sandiq hali yopiq"} image={state.opened ? "chest_open" : "lock"} gains={[]}
      sub={state.opened ? "Ertaga yangi vazifalar va yangi sandiq keladi." : "Uchala kunlik vazifani bajaring, sandiq shu yerda kutadi."} actions={home_} />;
  }
  return (
    <Reward closed party closedTitle="Kunlik sandiq" closedSub="Uchala vazifa bajarildi" title="Barakalla!" sub="Ertaga yangi sandiq keladi"
      gains={[{ art: "gem", value: got.gems, prefix: "+", label: "olmos" }, { art: "bolt", value: got.xp, prefix: "+", label: "XP" }]}
      onOpen={async () => {
        try {
          setGot(await api<{ gems: number; xp: number }>("/chest", { method: "POST" }));
          void reload();
          return true;
        } catch (e) {
          toast((e as Error).message, "error");
          return false;
        }
      }}
      actions={home_} />
  );
}
