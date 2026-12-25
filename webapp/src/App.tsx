import { useEffect, useRef } from "react";
import { Art, Btn, Sky } from "./components/kit";
import { BottomNav, TABS } from "./components/Nav";
import { Splash } from "./components/Skeleton";
import { ToastHost } from "./components/ui";
import { AdminApp } from "./pages/admin/AdminApp";
import { CardsPage } from "./pages/Cards";
import { ChestPage } from "./pages/Chest";
import { ExamPage } from "./pages/Exam";
import { HomePage } from "./pages/Home";
import { InvitePage } from "./pages/Invite";
import { IslandPage } from "./pages/Island";
import { LessonPage, type LessonMode } from "./pages/Lesson";
import { MashqPage } from "./pages/Mashq";
import { OldinPage } from "./pages/Oldin";
import { ProfilePage } from "./pages/Profile";
import { ProgressPage } from "./pages/Progress";
import { RatingPage } from "./pages/Rating";
import { goBack, useRoute } from "./lib/router";
import { StoreProvider, useStore } from "./lib/store";
import { tg } from "./lib/telegram";

/** Ichki sahifalar qaysi bo‘limga tegishli (menyuda shu belgilanadi) */
const OWNER: Record<string, string | null> = { "/orol": "/", "/exam": "/mashq", "/profile": null, "/progress": null, "/invite": null };

/** Telegram’ning "Orqaga" tugmasi */
function useBackButton(show: boolean) {
  useEffect(() => {
    const bb = tg?.BackButton;
    if (!bb || !tg?.initData) return;
    const onClick = () => goBack();
    if (show) { bb.show(); bb.onClick(onClick); } else bb.hide();
    return () => bb.offClick(onClick);
  }, [show]);
}

function UserApp() {
  const { path, params } = useRoute();
  const { home, error, reload } = useStore();
  useBackButton(!TABS.includes(path));

  // Asosiy bo‘limga qaytilganda (mashq, karta yoki o‘yindan keyin) ma’lumotni yangilaymiz:
  // seriya, vazifalar va olmos doim aniq bo‘lsin. Birinchi yuklashni StoreProvider qiladi.
  const firstLoad = useRef(true);
  useEffect(() => {
    if (firstLoad.current) { firstLoad.current = false; return; }
    if (TABS.includes(path) || path === "/profile") void reload();
  }, [path, reload]);

  if (error && !home) {
    return (
      <div className="grid min-h-screen place-items-center px-6">
        <Sky quiet />
        <div className="relative z-[1] w-full max-w-[380px] text-center text-white">
          <Art name="cloud" className="mx-auto mb-5 w-[190px]" />
          <h1 className="text-[29px] font-black">Ulanib bo‘lmadi</h1>
          <p className="mb-7 mt-2 text-[17px]">{error}</p>
          <Btn onClick={() => window.location.reload()}>Qayta urinish</Btn>
        </div>
      </div>
    );
  }
  if (!home) return <Splash />;

  if (path === "/sandiq") return <ChestPage />;
  if (path === "/cards") return <CardsPage key={params.toString()} tur={params.get("tur") ?? ""} davr={params.get("davr") ?? ""} />;
  if (path === "/lesson") {
    const mode = (params.get("mode") || "mixed") as LessonMode;
    const id = params.get("id") ? Number(params.get("id")) : null;
    return <LessonPage key={params.toString()} mode={mode} id={id} />;
  }
  const pages: Record<string, React.ReactNode> = {
    "/mashq": <MashqPage />, "/oldin": <OldinPage />, "/rating": <RatingPage />, "/exam": <ExamPage />,
    "/orol": <IslandPage id={Number(params.get("key")) || home.current} />,
    "/profile": <ProfilePage />, "/progress": <ProgressPage />, "/invite": <InvitePage />,
  };
  const active = path in pages ? (path in OWNER ? OWNER[path] : path) : "/";
  // Sahifa almashganda yumshoq paydo bo‘lish (faqat shaffoflik: transform "fixed" tugmalarni buzadi)
  return <><div key={path} className="animate-enter">{pages[path] ?? <HomePage />}</div><BottomNav active={active} /></>;
}

export default function App() {
  const { path } = useRoute();
  const isAdmin = path.startsWith("/admin");
  return (
    <>
      <StoreProvider enabled={!isAdmin}>
        {isAdmin ? <AdminApp /> : <UserApp />}
      </StoreProvider>
      <ToastHost />
    </>
  );
}
