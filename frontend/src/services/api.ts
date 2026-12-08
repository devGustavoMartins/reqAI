import type { Analysis } from '../types';
export async function request<T>(path:string, data?:unknown):Promise<T>{
 const response=await fetch('/api'+path,data===undefined?undefined:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 if(!response.ok){const body=await response.json().catch(()=>({}));throw new Error(typeof body.detail==='string'?body.detail:'Não foi possível concluir a operação. Verifique os campos e a conexão.');}
 return response.json();
}
export const list=()=>request<Analysis[]>('/analyses');
export const detail=(id:string)=>request<Analysis>('/analyses/'+id);
