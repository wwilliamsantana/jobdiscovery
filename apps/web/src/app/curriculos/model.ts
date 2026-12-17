export const labels = {
  name:"Nome", contact:"Contato", summary:"Resumo profissional",
  experience:"Experiência profissional", education:"Formação",
  projects:"Projetos", skills:"Competências", languages:"Idiomas",
};
export type Key = keyof typeof labels;
export type Content = Record<Key,string>;
export type Draft = { version:number; snapshot:{title:string;company:string;description:string|null}; content:Content };
export type Listed = { job_id:string; title:string; company:string; version:number };
