export type Job = {
  id:string; title:string; company:string; location:string|null; level:string; family:string;
  description:string; skills:string[]; published_at:string|null; last_seen_at:string;
  saved:boolean; hidden:boolean;
  origins:{source:string;url:string|null;apply:string|null}[]
};
export const empty = { q:"", location:"", level:"", family:"", source:"", skill:"", days:"", mode:"", contract:"", salary:"" };
export type Filters = typeof empty;
export type Search = {id:string;name:string;filters:Filters};
export type Summary = {
  worker:{recent:boolean;next_run:string}|null;
  last_run:{status:string;finished_at:string|null}|null;
  sources:{name:string;total:number;status:string|null;last_success:string|null;metrics:{partial_queries?:number;invalid?:number}|null}[]
};
export const levels:Record<string,string>={intern:"Estágio",trainee:"Trainee",junior:"Júnior",mid:"Pleno",senior:"Sênior",lead:"Liderança",unknown:"Não informado"};
export const areas:Record<string,string>={software:"Desenvolvimento",data:"Dados e BI",infra:"Infraestrutura",security:"Segurança",project:"Projetos",qa:"Qualidade",unknown:"Não informada"};
export const names:Record<string,string>={greenhouse:"Greenhouse",lever:"Lever",joonow:"Joonow",himalayas:"Himalayas",manual:"Manual"};
export const states:Record<string,string>={queued:"Na fila",running:"Em andamento",completed:"Concluída",partial:"Parcial",failed:"Falhou",skipped:"Adiada"};
export const entry=["intern","trainee","junior"];
export const fold=(v:string)=>v.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
export const stamp=(v:string|null|undefined)=>v?new Date(v).toLocaleString("pt-BR",{dateStyle:"short",timeStyle:"short",timeZone:"America/Fortaleza"}):"Não informada";
export function mode(j:Job){
 const s=fold(j.title+" "+j.location);
 return /h[iy]brid/.test(s)?"Híbrido":/remot|home office/.test(s)?"Remoto":/presencial|on.site/.test(s)?"Presencial":"";
}
export function city(j:Job){
 return (j.location||"").replace(/[, -]+(br|brazil|brasil)$/i,"").replace(/^Brazil, Remote$/i,"Brasil (remoto)").replace(/^Brazil$/,"Brasil")||"Não informado";
}
export function age(j:Job,now:number){
 if(!j.published_at) return "Sem data";
 const days=Math.max(0,Math.floor((now-Date.parse(j.published_at))/86400000));
 return days===0?"Hoje":days===1?"Ontem":"Há "+days+" dias";
}
export function matches(j:Job,f:Filters,now:number){
 const text=fold(j.title+" "+j.company+" "+j.skills.join(" "));
 const place=fold(city(j));
 return fold(f.q).trim().split(/\s+/).every(w=>text.includes(w))
 && place.includes(fold(f.location.trim()))
 && (!f.level || (f.level==="entry"?entry.includes(j.level):j.level===f.level))
 && (!f.source || j.origins.some(o=>o.source===f.source))
 && (!f.family || f.family===j.family)
 && (!f.skill || j.skills.includes(f.skill))
 && (!f.days || (j.published_at && now-Date.parse(j.published_at)<Number(f.days)*86400000))
 && (!f.mode || mode(j)===f.mode)
 && (!f.contract || new RegExp("\\b"+f.contract+"\\b","i").test(j.title+" "+j.description))
 && (!f.salary || /(?:R\$|US\$|USD|BRL|\$)\s*\d/i.test(j.description));
}
