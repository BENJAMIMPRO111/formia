import {useEffect,useRef,useState} from 'react';
import grapesjs from 'grapesjs';
import 'grapesjs/dist/css/grapes.min.css';
import {prepareEditor,exportEditorBody,editorCss} from './editor-safety';
import {esc} from './design-dna';
export function GrapesEditor({html,onSave}:{html:string;onSave:(html:string)=>void}){
 const host=useRef<HTMLDivElement>(null),instance=useRef<ReturnType<typeof grapesjs.init>|null>(null),initial=useRef(html),prepared=useRef<ReturnType<typeof prepareEditor>|null>(null),snapshot=useRef<{html:string;css:string}|null>(null),[error,E]=useState(''),[loaded,L]=useState(false);
 useEffect(()=>{if(!host.current)return;try{
 const doc=prepareEditor(initial.current);prepared.current=doc;
 const editor=grapesjs.init({container:host.current,height:'100%',width:'auto',storageManager:false,components:doc.body,style:doc.css,parser:{optionsHtml:{allowScripts:false,allowUnsafeAttr:false,allowUnsafeAttrValue:false}},assetManager:{upload:false},blockManager:{blocks:[{id:'heading',label:'Título',content:'<h2>Título</h2>'},{id:'text',label:'Texto',content:'<p>Seu texto aqui.</p>'},{id:'section',label:'Seção',content:'<section style="padding:32px"><h2>Nova seção</h2><p>Conteúdo</p></section>'},{id:'button',label:'Botão',content:'<button>Saiba mais</button>'},{id:'grid',label:'Duas colunas',content:'<section style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:24px;padding:32px"><div><h2>Título</h2><p>Conteúdo</p></div><div><h2>Título</h2><p>Conteúdo</p></div></section>'}]}});
 instance.current=editor;
 editor.on('load',()=>{snapshot.current={html:editor.getHtml(),css:editor.getCss()||''};L(true)});
 }catch(e){E(String(e))}return()=>{instance.current?.destroy();instance.current=null}},[]);
 function save(){const editor=instance.current,doc=prepared.current;if(!editor||!doc)return;const body=editor.getHtml(),css=editor.getCss()||'';
 if(snapshot.current&&body===snapshot.current.html&&css===snapshot.current.css){onSave(initial.current);return}
 // Original responsive/animation rules remain; editor rules follow and override them.
 const combined=editorCss(doc.originalCss+'\n'+css,false);
 onSave('<!doctype html><html lang="'+esc(doc.lang)+'"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="'+esc(doc.description)+'"><title>'+esc(doc.title)+'</title><style>'+combined+'</style></head><body class="'+esc(doc.bodyClass)+'">'+exportEditorBody(body)+'</body></html>');
 }
 return <div className="grapes-shell"><div className="tools"><button className="primary" disabled={!loaded} onClick={save}>Salvar edição avançada</button><small>CSS interno e imagens incorporadas preservados. Links e imagens remotas não são carregados no editor e são restaurados na exportação. Scripts e CSS externo não são importados.</small></div>{error&&<p role="alert">{error}</p>}<div ref={host} style={{flex:1,minHeight:400}}/></div>
}
