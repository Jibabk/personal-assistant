import { useEffect, useState } from "react";

import { type Conexao, consultarConexao } from "./conexao";

function descrever(conexao: Conexao): string {
  if (conexao.situacao === "consultando") return "Conectando à API…";
  if (conexao.situacao === "conectada") return "API conectada";
  return conexao.mensagem;
}

export function Tela() {
  const [conexao, setConexao] = useState<Conexao>({ situacao: "consultando" });

  useEffect(() => {
    consultarConexao().then(setConexao);
  }, []);

  return (
    <main>
      <h1>Assistente de estudos</h1>
      <p role="status" className={conexao.situacao}>
        {descrever(conexao)}
      </p>
    </main>
  );
}
