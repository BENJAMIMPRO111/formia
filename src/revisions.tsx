import {useState} from 'react';
import {History,RotateCcw,Clock3} from 'lucide-react';
import {safePreview} from './editor-safety';
export type Revision={id:string;at:number;html:string;label:string};
export function recordRevision(revisions:Revision[]|undefined,before:string|undefined,after:string|undefined,label:string):Revision[]{
 const previous=revisions||[];
 if(!before||before===after)return previous;
 const next=[{id:crypto.randomUUID(),at:Date.now(),html:before,label:label.slice(0,120)},...previous].slice(0,6);
 // Embedded media can be large. Limit history independently from current project.
 let bytes=0;return next.filter(r=>{const n=new Blob([r.html]).size;if(n+bytes>16*1024*1024)return false;bytes+=n;return true});
}
export function RevisionPanel({revisions,onRestore,locked}:{revisions:Revision[];onRestore:(html:string)=>void;locked?:boolean}){
 const [selected,S]=useState('');const item=revisions.find(r=>r.id===selected)||revisions[0];
 return <div className="revision-panel"><div className="revision-list"><h3><History size={17}/> Versões anteriores</h3><p>Até seis revisões, armazenadas neste computador. Alterações de código, chat e editor preservam a versão anterior dentro do limite de 16 MB.</p>{!revisions.length&&<p>Nenhuma alteração salva ainda.</p>}{revisions.map(r=><button key={r.id} className={item?.id===r.id?'selected':''} onClick={()=>S(r.id)}><Clock3 size={15}/><span>{r.label}<small>{new Date(r.at).toLocaleString('pt-BR')}</small></span></button>)}</div>{item&&<div className="revision-view"><iframe title="Prévia da versão anterior" sandbox="" srcDoc={safePreview(item.html)}/><button className="primary" disabled={locked} onClick={()=>{if(confirm('Restaurar esta versão? A versão atual será mantida no histórico dentro do limite de armazenamento.'))onRestore(item.html)}}><RotateCcw size={16}/>Restaurar versão</button></div>}</div>
}
