import { api } from "../data";
import type { Listed } from "./model";

export const dynamic = "force-dynamic";

export default async function Resumes(){
  const rows:Listed[] = await api("/resumes");
  return <main className="studio"><a href="/">← Explorar vagas</a><h1>Meus currículos</h1>
    {rows.length ? <ul>{rows.map(row=><li key={row.job_id}><a href={"/curriculos/"+row.job_id}>{row.title} · {row.company}</a> · Versão {row.version}</li>)}</ul>
    : <p>Abra uma vaga no painel e selecione “Preparar currículo” para começar.</p>}</main>;
}
