import {useEffect,useRef,useState} from 'react';
import grapesjs from 'grapesjs';
import 'grapesjs/dist/css/grapes.min.css';
import DOMPurify from 'dompurify';
export function GrapesEditor({html,onSave}:{html:string;onSave:(html:string)=>void}){
 const host=useRef<HTMLDivElement>(null),instance=useRef<ReturnType<typeof grapesjs.init>|null>(null),initial=useRef(html),[error,E]=useState('');
 useEffect(()=>{if(!host.current)return;try{
 const doc=new DOMParser().parseFromString(initial.current,'text/html');
 // No scripts, custom components, forms or remote assets in the editor.
 const body=DOMPurify.sanitize(doc.body.innerHTML,{FORBID_TAGS:['script','iframe','object','embed','form','link','meta','base','style','svg','math'],FORBID_ATTR:['srcset','action','formaction','poster','ping','srcdoc','href','src','style','data-gjs-type'],ALLOW_DATA_ATTR:false});
 const editor=grapesjs.init({container:host.current,height:'100%',width:'auto',storageManager:false,components:body,style:'',parser:{optionsHtml:{allowScripts:false,allowUnsafeAttr:false,allowUnsafeAttrValue:false}},assetManager:{upload:false},blockManager:{blocks:[{id:'heading',label:'Título',content:'<h2>Título</h2>'},{id:'text',label:'Texto',content:'<p>Seu texto aqui.</p>'},{id:'section',label:'Seção',content:'<section style="padding:32px"><h2>Nova seção</h2><p>Conteúdo</p></section>'},{id:'button',label:'Botão',content:'<button>Saiba mais</button>'}]}});
 instance.current=editor;
 }catch(e){E(String(e))}return()=>{instance.current?.destroy();instance.current=null}},[]);
 function save(){const editor=instance.current;if(!editor)return;const safe=DOMPurify.sanitize(editor.getHtml(),{FORBID_TAGS:['script','iframe','object','embed','form','link','meta','base'],FORBID_ATTR:['srcdoc','action','formaction']});const css=editor.getCss()||'';onSave('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Formia</title><style>'+css.replace(/<\/style/gi,'')+'</style></head><body>'+safe+'</body></html>')}
 return <div style={{display:'flex',flexDirection:'column',flex:1,minHeight:0}}><div className="tools"><button className="primary" onClick={save}>Salvar edição avançada</button><small>Importação sanitizada: estilos e mídias originais são removidos. Salve somente se desejar substituir o layout.</small></div>{error&&<p>{error}</p>}<div ref={host} style={{flex:1,minHeight:400}}/></div>
}
