"use client";
import { useEffect,useState } from "react";
import { save,baseContent } from "./actions";
import { labels,type Key,type Draft,type Listed } from "./model";

const fields=Object.keys(labels) as Key[];

export function Editor({id,draft,bases}:{id:string;draft:Draft;bases:Listed[]}){
  const [base,selectBase]=useState<Listed|null>(null);
  const [content,edit]=useState(draft.content);
  const [saved,setSaved]=useState(draft.content);
  const [version,setVersion]=useState(draft.version);
  const [pending,setPending]=useState(false);
  const [message,notify]=useState("");
  const dirty=fields.some(key=>saved[key]!==content[key]);
  const filled=fields.filter(key=>content[key].trim());
  useEffect(()=>{
    if(!dirty)return;
    const warn=(event:BeforeUnloadEvent)=>event.preventDefault();
    window.addEventListener("beforeunload",warn);
    return ()=>window.removeEventListener("beforeunload",warn);
  },[dirty]);
  async function persist(){
    setPending(true);
    try {
      const result=await save(id,version,content,base?{job_id:base.job_id,version:base.version}:null);
      if(result.version){setVersion(result.version);setSaved(content);notify("Versão salva.");}
      else notify(result.error || "Falha ao salvar.");
    } catch {notify("Falha de conexão. Seu texto continua no editor.");}
    finally {setPending(false);}
  }
  return <main className="studio"><div className="workspace"><a href="/curriculos">← Meus currículos</a>
    <h1>Preparar currículo</h1><p>{draft.snapshot.title} · {draft.snapshot.company}</p>
    <details><summary>Consultar descrição da vaga</summary><p>{draft.snapshot.description || "Descrição não informada."}</p></details></div>
    <div className="studioGrid"><section className="workspace fields" aria-label="Editar currículo">
    {!version && bases.length>0 && !filled.length && <label>Começar de um currículo salvo
      <select defaultValue="" disabled={pending} onChange={async event=>{
        const source=bases.find(row=>row.job_id===event.target.value);
        if(!source)return;
        setPending(true);
        try {edit(await baseContent(source.job_id,source.version));selectBase(source);}
        catch {notify("Falha ao carregar a base.");}
        finally {setPending(false);}
      }}><option value="">Escolher base</option>{bases.map(row=><option value={row.job_id} key={row.job_id}>{row.title} · {row.company} · v{row.version}</option>)}</select>
    </label>}
    {fields.map(key=><label key={key}>{labels[key]}<textarea rows={key==="name"||key==="contact"?1:4} maxLength={10000}
      disabled={pending} value={content[key]} onChange={event=>{edit({...content,[key]:event.target.value});notify("");}}/></label>)}
    <div className="tools"><button disabled={!dirty||!filled.length||pending} onClick={persist}>{pending?"Salvando…":"Salvar versão"}</button>
    <button disabled={!filled.length} onClick={()=>window.print()}>Imprimir / PDF</button></div>
    <p role="status">{message} {dirty?"Alterações pendentes":version?"Versão "+version:"Rascunho vazio"}</p></section>
    <section className="paper" aria-label="Prévia do currículo"><h2 className="workspace">Prévia do currículo</h2>
    {!filled.length&&<p>Preencha um campo para ver a prévia.</p>}
    {filled.map(key=>key==="name"?<h2 key={key}>{content.name}</h2>:<section key={key}>{key!=="contact"&&<h3>{labels[key]}</h3>}<p>{content[key]}</p></section>)}</section></div></main>;
}
