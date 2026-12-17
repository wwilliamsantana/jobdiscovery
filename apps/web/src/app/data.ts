import type {Job,Search,Summary} from "./model";
const root="http://127.0.0.1:8000/api/v1";

export async function api(path:string, method="GET", body?:unknown) {
  const response=await fetch(root+path,{
    method, headers:{"x-job-discovery":"local","Content-Type":"application/json"},
    cache:"no-store",signal:AbortSignal.timeout(12000),redirect:"error",
    body:body===undefined?undefined:JSON.stringify(body)
  });
  if(!response.ok) throw new Error("API "+response.status);
  return response.json();
}
export async function catalog(){
  const items:Job[]=[];
  let offset:number|null=0;
  while(offset!==null){
    const page:{items:Job[];next:number|null}=await api("/jobs?limit=100&offset="+offset);
    items.push(...page.items);
    offset=page.next;
  }
  return Array.from(new Map(items.map(item=>[item.id,item])).values());
}
export async function load(){
 const [jobs,searches,status]:[Job[],Search[],Summary]=await Promise.all([catalog(),api("/searches"),api("/sources")]);
 return {jobs,searches,status,now:Date.now()};
}
