"use server";
import {api} from "./data";
import type {Filters, Search} from "./model";
const valid=(id:string)=>{if(!/^[a-f0-9-]{36}$/i.test(id)) throw new Error("ID inválido");return id};
export async function mark(id:string,field:"saved"|"hidden",value:boolean){
  if(!["saved","hidden"].includes(field))throw new Error("Opção inválida");
  await api("/jobs/"+valid(id)+"/preference","PUT",{field,value});
}
export async function saveSearch(name:string, filters:Filters):Promise<Search>{
  return api("/searches","POST",{name,filters});
}
export async function removeSearch(id:string){
  await api("/searches/"+valid(id),"DELETE");
}
export async function importJob(form:FormData):Promise<string>{
  const row=Object.fromEntries(form);
  const result=await api("/jobs/import","POST",{...row,url:row.url||null});
  return result.id;
}
