import {useEffect,useRef,useState} from 'react';
import {MoreHorizontal,Pin,Archive,Lock,Unlock,Trash2,PenLine,Share2} from 'lucide-react';
export type ChatInfo={id:string;name:string;pinned?:boolean;archived?:boolean;locked?:boolean};
export type ChatAction='rename'|'pin'|'archive'|'lock'|'delete'|'share';
export function ChatMenu({chat,onAction,disabled=false}:{chat:ChatInfo;onAction:(action:ChatAction)=>void;disabled?:boolean}){
 const [open,O]=useState(false);const root=useRef<HTMLDivElement>(null);
 useEffect(()=>{if(!open)return;const close=(e:PointerEvent)=>{if(!root.current?.contains(e.target as Node))O(false)};const key=(e:KeyboardEvent)=>{if(e.key==='Escape')O(false)};document.addEventListener('pointerdown',close);document.addEventListener('keydown',key);return()=>{document.removeEventListener('pointerdown',close);document.removeEventListener('keydown',key)}},[open]);
 const options=[['rename',PenLine,'Renomear'],['pin',Pin,chat.pinned?'Desafixar':'Fixar'],['archive',Archive,chat.archived?'Desarquivar':'Arquivar'],['lock',chat.locked?Unlock:Lock,chat.locked?'Desbloquear edição':'Bloquear edição'],['share',Share2,'Compartilhar'],['delete',Trash2,'Excluir']] as const;
 return <div className="chat-menu" ref={root}><button disabled={disabled} aria-label={'Opções de '+chat.name} title="Opções da conversa" aria-expanded={open} onClick={()=>O(!open)}><MoreHorizontal size={18}/></button>{open&&<div className="chat-dropdown">{options.map(([action,Icon,label])=><button key={action} className={action==='delete'?'danger':''} onClick={()=>{O(false);onAction(action)}}><Icon size={16}/>{label}</button>)}</div>}</div>
}
