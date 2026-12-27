export type Conexao =
  | { situacao: "consultando" }
  | { situacao: "conectada" }
  | { situacao: "com-erro"; mensagem: string };

const SEM_CONEXAO = "Sem conexão com a API. Verifique se o assistente está em execução.";
const RESPOSTA_INESPERADA = "A API respondeu de forma inesperada.";

async function lerMensagemDeErro(resposta: Response): Promise<string> {
  try {
    const { mensagem } = await resposta.json();
    return typeof mensagem === "string" ? mensagem : RESPOSTA_INESPERADA;
  } catch {
    return RESPOSTA_INESPERADA;
  }
}

export async function consultarConexao(): Promise<Conexao> {
  let resposta: Response;
  try {
    resposta = await fetch("/estado");
  } catch {
    return { situacao: "com-erro", mensagem: SEM_CONEXAO };
  }
  if (resposta.ok) return { situacao: "conectada" };
  return { situacao: "com-erro", mensagem: await lerMensagemDeErro(resposta) };
}
