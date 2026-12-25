import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import { initTelegram, tg } from "./lib/telegram";
import { applyTheme } from "./lib/theme";
import "./index.css";

initTelegram();
applyTheme();
tg?.onEvent?.("themeChanged", applyTheme);
window.matchMedia?.("(prefers-color-scheme: dark)").addEventListener?.("change", applyTheme);

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
