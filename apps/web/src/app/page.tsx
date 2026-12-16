export const dynamic = "force-dynamic";

async function check() {
  try {
    const response = await fetch("http://127.0.0.1:8000/health", {
      cache: "no-store", signal: AbortSignal.timeout(5000), redirect: "error"
    });
    const data = await response.json();
    if (response.ok && data.status === "ok" && data.database === "ready") return "ready";
    if (response.status === 503 && data.database === "unavailable") return "database";
  } catch {
    // O serviço pode estar desligado durante o desenvolvimento local.
  }
  return "offline";
}

export default async function Page() {
  const state = await check();
  const online = state !== "offline";
  const ready = state === "ready";
  const time = new Date().toLocaleTimeString("pt-BR", {timeZone:"America/Fortaleza"});
  return <main className={ready ? "" : "warning"}>
    <header><strong><span aria-hidden="true">◒</span> Job Discovery</strong>Ambiente local</header>
    <section>
      <div>
        <small>01 / Diagnóstico</small>
        <h1>{ready ? "Conexão ativa" : online ? "Banco indisponível" : "API indisponível"}</h1>
        <p>{ready ? "A API e o banco de dados estão prontos. A coleta automática ainda está desativada."
           : online ? "Confira se o PostgreSQL está em execução e se as migrações foram aplicadas."
           : "Inicie a API local na porta 8000 e verifique a conexão novamente."}</p>
      </div>
      <svg viewBox="0 0 240 190" aria-hidden="true">
        {[20,36,52,68,84].map(r=><circle key={r} cx="120" cy="95" r={r} fill="none" stroke="currentColor" opacity=".24"/>)}
        <path d="M120 95L190 49A84 84 0 0 0 120 11Z" fill="currentColor" opacity=".14"/>
        <path d="M120 95L190 49" stroke="currentColor" strokeWidth="2"/>
        <circle cx="120" cy="95" r="6" fill="currentColor"/>
        {ready && <circle cx="164" cy="66" r="5" fill="currentColor"/>}
      </svg>
    </section>
    <dl>
      <div><dt>API local</dt><dd>{online ? "Conectada" : "Sem resposta"}</dd></div>
      <div><dt>PostgreSQL</dt><dd>{ready ? "Conectado" : online ? "Indisponível" : "Não verificado"}</dd></div>
    </dl>
    <footer><span>Consulta às {time} · Fortaleza</span><a href="/">Verificar novamente <span aria-hidden="true">↻</span></a></footer>
  </main>;
}
