"use client";
import {useEffect,useRef,useState,useTransition} from "react";
import {useRouter} from "next/navigation";
import {Search as Lens,Bookmark,BriefcaseBusiness,SlidersHorizontal,Plus,RefreshCw} from "lucide-react";
import {age,city,empty,levels,areas,names,matches,entry,states,type Job,type Search,type Summary} from "./model";
import {mark,saveSearch,removeSearch,importJob} from "./mutations";
import {requestSync} from "./actions";
import {Logo,Detail,Save} from "./detail";

export default function Panel({jobs,searches,status,now}:{jobs:Job[];searches:Search[];status:Summary;now:number}){
 const router=useRouter(),[pending,start]=useTransition();
 const [view,V]=useState("Todas"),[f,F]=useState(empty),[id,I]=useState(""),[menu,M]=useState(""),[msg,N]=useState(""),[sort,S]=useState("recent"),[phone,P]=useState(false);
 const rows=jobs.filter(j=>(view==="Ocultas"?j.hidden:!j.hidden&&(view!=="Salvas"||j.saved))&&matches(j,f,now));
 if(sort==="company")rows.sort((a,b)=>a.company.localeCompare(b.company));
 if(sort==="entry")rows.sort((a,b)=>Number(entry.includes(b.level))-Number(entry.includes(a.level)));
 const j=rows.find(x=>x.id===id)||rows[0];
 const opener=useRef<HTMLButtonElement|null>(null);
 useEffect(()=>{
   if(!phone)return;
   const mobile=window.matchMedia("(max-width:760px)");
   if(!mobile.matches || !j){P(false);return}
   document.querySelector<HTMLButtonElement>(".detail .back")?.focus();
   const close=(event:KeyboardEvent)=>{if(event.key==="Escape")P(false)};
   const resize=()=>{if(!mobile.matches)P(false)};
   window.addEventListener("keydown",close);
   mobile.addEventListener("change",resize);
   return ()=>{
     window.removeEventListener("keydown",close);
     mobile.removeEventListener("change",resize);
     opener.current?.focus({preventScroll:true});
   };
 },[phone,j?.id]);
 function act(fn:()=>Promise<void>){start(async()=>{try{await fn();router.refresh()}catch{N("Confira os dados e tente novamente.")}})}
 const toggle=(job:Job,k:"saved"|"hidden")=>act(async()=>{await mark(job.id,k,!job[k]);N("Preferência atualizada")});
 function select(k:keyof typeof empty,label:string,opts:Record<string,string>){return <label>{label}<select aria-label={label} value={f[k]} onChange={e=>F({...f,[k]:e.target.value})}><option value="">Todas as opções</option>{Object.entries(opts).map(([v,l])=><option key={v} value={v}>{l}</option>)}</select></label>}
 return <><header><strong>◈ Job Discovery</strong><nav>{["Todas","Salvas","Ocultas"].map(v=><button aria-pressed={v===view} key={v} onClick={()=>{V(v);P(false)}}>{v}</button>)}<a href="/curriculos">Currículos</a></nav><button onClick={()=>M(menu==="add"?"":"add")}><Plus/>Adicionar vaga</button></header>
 <main className={phone?"reading":""}><div className="heading"><h1>Explorar vagas</h1><button onClick={()=>M(menu==="status"?"":"status")}><span className="dot"/>Fontes de vagas</button></div>
 <div className="filters"><Lens/><input type="search" aria-label="Buscar vagas" placeholder="Cargo, empresa ou tecnologia" value={f.q} onChange={e=>F({...f,q:e.target.value})}/><input aria-label="Localização" placeholder="Localização" value={f.location} onChange={e=>F({...f,location:e.target.value})}/><button onClick={()=>M(menu==="filters"?"":"filters")}><SlidersHorizontal/>Filtros</button><button onClick={()=>M(menu==="search"?"":"search")}><Bookmark/>Buscas salvas</button></div>
 {menu&&<section className="drawer"><button className="close" onClick={()=>M("")}>Fechar ×</button>
 {menu==="filters"&&<>{select("level","Senioridade",{entry:"Início de carreira",...levels})}{select("family","Área",areas)}{select("source","Fonte",names)}{select("mode","Modalidade",{Remoto:"Remoto",Híbrido:"Híbrido",Presencial:"Presencial"})}{select("days","Publicação",{7:"Última semana",30:"Último mês"})}{select("skill","Tecnologia",Object.fromEntries([...new Set(jobs.flatMap(x=>x.skills))].sort().map(x=>[x,x])))}{select("contract","Contrato mencionado",{CLT:"CLT",PJ:"PJ"})}{select("salary","Salário",{yes:"Valor mencionado"})}<button onClick={()=>F(empty)}>Limpar filtros</button></>}
 {menu==="search"&&<><form action={d=>act(async()=>{await saveSearch(String(d.get("name")),f);N("Busca salva")})}><input required name="name" aria-label="Nome da busca" placeholder="Nome da busca"/><button>Salvar busca atual</button></form>{searches.map(s=><div key={s.id}><button onClick={()=>{F({...empty,...s.filters});V("Todas");M("")}}>{s.name}</button><button aria-label={"Excluir "+s.name} onClick={()=>act(async()=>{await removeSearch(s.id)})}>×</button></div>)}</>}
 {menu==="add"&&<form action={d=>act(async()=>{const newId=await importJob(d);I(newId);F(empty);V("Todas");M("");N("Vaga adicionada")})}>{["title","company","location","url"].map((k,i)=><input key={k} name={k} required={i<2} placeholder={["Cargo","Empresa","Localização","Link HTTPS opcional"][i]} aria-label={["Cargo","Empresa","Localização","Link"][i]}/>)}<textarea name="description" required placeholder="Cole a descrição da vaga" aria-label="Descrição"/><button>Adicionar ao catálogo</button></form>}
 {menu==="status"&&<>{status.sources.map(s=><p key={s.name}>{names[s.name]} · {s.total} anúncios · {states[s.status||""]||"Aguardando"}</p>)}<button disabled={pending} onClick={()=>act(async()=>N(await requestSync()))}><RefreshCw/>Atualizar vagas</button></>}
 </section>}
 <div role="status">{msg}</div><div className="board"><section className="results"><div className="resultTop"><b>{rows.length} vagas encontradas</b><select aria-label="Ordenação" value={sort} onChange={e=>S(e.target.value)}><option value="recent">Mais recentes</option><option value="entry">Início de carreira</option><option value="company">Empresa A–Z</option></select></div><div className="list">{rows.map(x=><div key={x.id} className={"item "+(x.id===j?.id?"active":"")}><button className="job" onClick={event=>{opener.current=event.currentTarget;I(x.id);P(window.matchMedia("(max-width:760px)").matches)}}><Logo company={x.company}/><span><b>{x.title}</b><small>{x.company}</small><small>{city(x)} · {age(x,now)}</small></span></button><Save job={x} toggle={()=>toggle(x,"saved")}/></div>)}{!rows.length&&<p>Nenhuma vaga encontrada.</p>}</div></section>{j&&<Detail key={j.id} job={j} now={now} back={()=>P(false)} toggle={k=>toggle(j,k)} notify={N}/>}</div></main></>
}
