"use server";
import { api } from "../data";
import type { Content } from "./model";

export async function save(id:string, version:number, content:Content, base:{job_id:string;version:number}|null){
  if(!/^[a-f0-9-]{36}$/i.test(id)) throw new Error("ID inválido");
  try {
    const result:{version:number}=await api("/resumes/"+id,"PUT",{version,content,base});
    return {version:result.version};
  } catch(error){
    return {error:error instanceof Error && error.message==="API 409"
      ? "Outra aba salvou uma versão. Copie suas alterações antes de recarregar."
      : "Falha ao salvar. Seu texto continua no editor."};
  }
}

export async function baseContent(id:string,version:number):Promise<Content>{
  if(!/^[a-f0-9-]{36}$/i.test(id) || !Number.isSafeInteger(version)) throw new Error("Base inválida");
  const result=await api("/resumes/"+id+"/versions/"+version);
  return result.content;
}
