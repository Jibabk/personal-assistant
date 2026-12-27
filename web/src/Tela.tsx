import { useEffect, useState } from "react";

import { type Conexao, consultarConexao } from "./conexao";

const INTERVALO_EM_MS = 15_000;

function descrever(conexao: Conexao): string {
  if (conexao.situacao === "consultando") return "Conectando à API…";
  if (conexao.situacao === "conectada") return "API conectada";
  return conexao.mensagem;
}

export function Tela() {
  const [conexao, setConexao] = useState<Conexao>({ situacao: "consultando" });

  useEffect(() => {
    const atualizar = () => consultarConexao().then(setConexao);
    atualizar();
    const repeticao = setInterval(atualizar, INTERVALO_EM_MS);
    return () => clearInterval(repeticao);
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
