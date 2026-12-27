import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { Tela } from "./Tela";
import "./estilo.css";

createRoot(document.getElementById("raiz")!).render(
  <StrictMode>
    <Tela />
  </StrictMode>,
);
