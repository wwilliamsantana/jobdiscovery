import {load} from "./data";
import Panel from "./panel";
export const dynamic="force-dynamic";

export default async function Page(){
  try {
    const data=await load();
    return <Panel {...data}/>;
  } catch {
    return <main className="empty"><h1>Catálogo indisponível</h1><p>Verifique a API e o PostgreSQL locais.</p><a href="/">Tentar novamente</a></main>;
  }
}
