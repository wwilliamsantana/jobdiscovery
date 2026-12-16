import { Refresh } from "./refresh";

export const dynamic = "force-dynamic";

type Source = {
  name: string;
  enabled: boolean;
  total: number;
  status: string | null;
  last_success: string | null;
  metrics: {partial_queries?: number; invalid?: number} | null;
};
type Summary = {
  catalog: {jobs: number; entry: number; origins: number};
  worker: {recent: boolean; next_run: string} | null;
  last_run: {status: string; started_at: string | null} | null;
  sources: Source[];
};
const names: Record<string,string> = {
  greenhouse:"Greenhouse", himalayas:"Himalayas", lever:"Lever", joonow:"Joonow"
};
const labels: Record<string,string> = {
  completed:"Concluída", partial:"Parcial", failed:"Falhou", skipped:"Adiada",
  running:"Em andamento", queued:"Na fila"
};
const clock = (value?: string | null) => value
  ? new Date(value).toLocaleString("pt-BR",{timeZone:"America/Fortaleza",dateStyle:"short",timeStyle:"short"})
  : "—";

async function load(): Promise<Summary | null> {
  try {
    const response = await fetch("http://127.0.0.1:8000/api/v1/sources", {
      cache:"no-store", redirect:"error", signal:AbortSignal.timeout(5000)
    });
    if (response.ok) return await response.json();
  } catch {
    // A API pode estar desligada durante o desenvolvimento.
  }
  return null;
}

export default async function Page() {
  const data = await load();
  const state = data?.last_run?.status ?? "";
  const busy = state === "queued" || state === "running";
  return <main className={data ? "" : "warning"}>
    <header><strong><span aria-hidden="true">◒</span> Job Discovery</strong>Ambiente local</header>
    {!data ? <section><div>
      <h1>Catálogo indisponível</h1>
      <p>Confira a API local e o PostgreSQL. A última coleta pode estar salva.</p>
      <a href="/">Tentar novamente</a>
    </div></section> : <>
      <section>
        <div>
          <small>Coleta de vagas · Brasil</small>
          <h1>{data.catalog.jobs} vagas de tecnologia</h1>
          <p>{data.catalog.entry} de estágio, trainee ou nível júnior. O catálogo reúne {data.catalog.origins} anúncios de origem.</p>
          <Refresh busy={busy}/>
        </div>
        <svg viewBox="0 0 240 190" aria-hidden="true">
          {[20,36,52,68,84].map(r=><circle key={r} cx="120" cy="95" r={r} fill="none" stroke="currentColor" opacity=".24"/>)}
          <path d="M120 95L190 49A84 84 0 0 0 120 11Z" fill="currentColor" opacity=".14"/>
          <path d="M120 95L190 49" stroke="currentColor" strokeWidth="2"/>
          <circle cx="120" cy="95" r="6" fill="currentColor"/>
          <circle cx="164" cy="66" r="5" fill="currentColor"/>
        </svg>
      </section>
      <h2>Última coleta · {labels[state] ?? "Aguardando início"}</h2>
      <table>
        <thead><tr><th>Fonte</th><th>Anúncios</th><th>Resultado</th><th>Última leitura com dados</th></tr></thead>
        <tbody>{data.sources.map(s=><tr key={s.name}>
          <th scope="row">{names[s.name]}</th><td>{s.total}</td>
          <td>{!s.enabled ? "Desativada" : labels[s.status ?? ""] ?? "Pendente"}
            {!!s.metrics?.partial_queries && <span> · há mais páginas</span>}
            {!!s.metrics?.invalid && <span> · registros inválidos</span>}
          </td>
          <td>{clock(s.last_success)}</td>
        </tr>)}</tbody>
      </table>
      <footer>
        <span>{data.worker?.recent ? "Próxima coleta em " + clock(data.worker.next_run) + " · Fortaleza" : "Agendador sem sinal recente"}</span>
        <span><a href="https://www.joonow.com/">Vagas via Joonow</a> · <a href="https://himalayas.app/">Vagas via Himalayas</a></span>
      </footer>
    </>}
  </main>;
}
