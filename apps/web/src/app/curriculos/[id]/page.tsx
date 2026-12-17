import { notFound } from "next/navigation";
import { api } from "../../data";
import { Editor } from "../editor";
import type { Draft, Listed } from "../model";

export const dynamic = "force-dynamic";

export default async function Page({params}:{params:Promise<{id:string}>}){
  const {id}=await params;
  if(!/^[a-f0-9-]{36}$/i.test(id)) notFound();
  let draft:Draft;
  try { draft=await api("/resumes/"+id); }
  catch(error){if(error instanceof Error && error.message==="API 404") notFound(); throw error;}
  const bases:Listed[]=draft.version ? [] : await api("/resumes");
  return <Editor id={id} draft={draft} bases={bases}/>;
}
