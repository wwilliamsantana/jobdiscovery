"use server";

export async function requestSync() {
  try {
    const response = await fetch("http://127.0.0.1:8000/api/v1/sync-runs", {
      method: "POST", headers: { "X-Job-Discovery": "local" },
      redirect: "error", signal: AbortSignal.timeout(6000)
    });
    if (response.status === 429) {
      return "Aguarde " + (response.headers.get("Retry-After") ?? "alguns") + " segundos antes de atualizar.";
    }
    if (response.status === 202) {
      const run = await response.json();
      return run.status === "running" ? "Já existe uma coleta em andamento." : "Solicitação registrada.";
    }
  } catch {
    // Uma falha de comunicação não confirma o cancelamento da coleta.
  }
  return "Não foi possível confirmar a solicitação. Verifique a conexão.";
}
