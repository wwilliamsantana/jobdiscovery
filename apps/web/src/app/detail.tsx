import {Bookmark,MapPin,Clock3,ArrowUpRight,Link2,EyeOff,Eye,ArrowLeft,BriefcaseBusiness,Layers3} from "lucide-react";
import { type Job, names,levels,areas,city,age,stamp,mode } from "./model";

export function Logo({company}:{company:string}){
 const initials=company.split(/\s+/).slice(0,2).map(w=>w[0]).join("").toUpperCase();
 if(company==="C6 Bank") return <b className="logo c6">C6</b>;
 if(company==="ilia") return <b className="logo ilia">íli<span>a</span></b>;
 if(company==="Verity") return <b className="logo verity">V<span>.</span></b>;
 if(company==="Inter") return <b className="logo inter">inter</b>;
 if(company==="XP Inc.") return <b className="logo xp">XP</b>;
 return <b className={"logo tone"+(company.charCodeAt(0)+company.length)%6}>{initials}</b>;
}

export function Save({job,toggle}:{job:Job;toggle:()=>void}){
 return <button title={job.saved?"Remover das salvas":"Salvar vaga"} aria-label={(job.saved?"Remover das salvas: ":"Salvar vaga: ")+job.title} aria-pressed={job.saved} className="icon save" onClick={toggle}><Bookmark fill={job.saved?"currentColor":"none"}/></button>;
}

function Artwork(){
 return <svg viewBox="0 0 780 110" preserveAspectRatio="none" className="art" aria-hidden="true">
  <defs>
    <linearGradient id="sky" x1="0" y1="1" x2="1" y2="0"><stop stopColor="#d9e8ff"/><stop offset=".48" stopColor="#c1d7ff"/><stop offset="1" stopColor="#96b8fd"/></linearGradient>
    <linearGradient id="swell" x1="0" y1="0" x2="1" y2="0"><stop stopColor="#809fff"/><stop offset=".6" stopColor="#3b71ed"/><stop offset="1" stopColor="#7faaff"/></linearGradient>
  </defs>
  <path d="M0 0H780V110H0Z" fill="url(#sky)"/>
  {Array.from({length:35},(_,i)=><path key={i} d={`M-10 ${55+i*2.8} C140 ${-40+i*5},230 ${220-i*2},410 ${66+i*1.9} S670 ${-70+i*4},800 ${33+i*2.8}`} stroke="url(#swell)" strokeWidth="1" opacity=".6" fill="none"/>)}
  {Array.from({length:22},(_,i)=><path key={i} d={`M-5 ${100+i*3} Q210 ${-50+i*2} 432 ${62+i*1.3} T790 ${-24+i*5}`} stroke="white" strokeWidth="1" opacity=".65" fill="none"/>)}
 </svg>
}

function Description({text}:{text:string}){
 const sections=text.replace(/^(Nossa área de CRM) (?=Nossa área de CRM)/,"")
  .replace(/(Suas atividades como CSixer|O que esperamos de você|O que buscamos|Benefícios e vantagens|Requisitos e qualificações|Responsabilidades e atribuições|Informações adicionais|Requisitos obrigatórios|Principais responsabilidades|What you'll do|About the role)\s*:?\s+/gi,"\n##$1\n")
  .split(/\n+/).filter(Boolean);
 return <>{sections.map((s,i)=>{
   if(s.startsWith("##"))return <h3 key={i}>{s.slice(2)}</h3>;
   if(s.split("; ").length>=4)return <ul key={i}>{s.split("; ").map((line,k)=><li key={k}>{line}</li>)}</ul>;
   const lines=s.split(/(?<=\.) (?=[A-ZÀ-Ú])/);
   const chunks=[];
   for(let k=0;k<lines.length;k+=3)chunks.push(<p key={k}>{lines.slice(k,k+3).join(" ")}</p>);
   return <div key={i}>{chunks}</div>;
 })}</>;
}

type Props={job:Job;now:number;back:()=>void;toggle:(f:"hidden"|"saved")=>void;notify:(s:string)=>void};
export function Detail({job:j,now,back,toggle,notify}:Props){
 const origin=j.origins[0];
 const external=origin.url;
 async function copy(){
   try{await navigator.clipboard.writeText(external||location.href);notify("Link copiado");}
   catch{notify("Não foi possível copiar o link.");}
 }
 return <article className="detail" aria-label="Detalhes da vaga">
  <button className="back" onClick={back}><ArrowLeft/> Voltar às vagas</button>
  <Artwork/>
  <div className="inside">
   <div className="actionLine"><Logo company={j.company}/>
    <div className="tools">
     {external&&<button className="icon" aria-label="Copiar link" title="Copiar link" onClick={copy}><Link2/></button>}
     <button className="icon" title={j.hidden?"Mostrar vaga":"Ocultar vaga"} aria-label={j.hidden?"Mostrar vaga":"Ocultar vaga"} onClick={()=>toggle("hidden")}>{j.hidden?<Eye/>:<EyeOff/>}</button>
     <Save job={j} toggle={()=>toggle("saved")}/>
    </div>
   </div>
   <div className="company">{j.company}</div>
   <h2>{j.title}</h2>
   <div className="meta"><span><MapPin/>{city(j)}</span><span title={stamp(j.published_at)}><Clock3/>{j.published_at?age(j,now):"Data não informada"}</span></div>
   <div className="tags">
     {j.level!=="unknown"&&<span><BriefcaseBusiness/>{levels[j.level]}</span>}
     {j.family!=="unknown"&&<span><Layers3/>{areas[j.family]}</span>}
     {mode(j)&&<span>{mode(j)}</span>}
   </div>
   <div className="go"><a href={"/curriculos/"+j.id}>Preparar currículo</a>
     {external&&<a className="primary" target="_blank" rel="noopener noreferrer" href={external}>Ver vaga original <ArrowUpRight/></a>}
     <div className="sources">{j.origins.map(o=><span key={o.url}>Via {o.url?<a href={o.url} target="_blank" rel="noopener noreferrer">{names[o.source]}</a>:"importação manual"}</span>)}</div>
   </div>
   <div className="body">
    <h3>Sobre a vaga</h3>
    {j.description?<Description text={j.description}/>:<p>A fonte não enviou a descrição na listagem. Consulte a vaga original para conferir as atividades e os requisitos.</p>}
    {!!j.skills.length&&<><h3>Tecnologias mencionadas</h3><div className="tags">{j.skills.map(s=><span key={s}>{s}</span>)}</div></>}
    <p className="fine">Última leitura em {stamp(j.last_seen_at)} · {origin.source==="manual"?"Adicionada por você":"Anúncio informado pela API. Confira a disponibilidade na fonte."}</p>
    {origin.apply && origin.apply!==external&&<a className="primary" href={origin.apply} target="_blank" rel="noopener noreferrer">Ir para candidatura <ArrowUpRight/></a>}
   </div>
  </div>
 </article>;
}
