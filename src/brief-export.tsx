import {useState} from 'react';
import {catalogSkills} from './design-catalog';
import {selectSkills} from './skills';
import {designRules,type Message} from './assistant';
export function BriefExport({messages}:{messages:Message[]}){
 const [custom,C]=useState(''),[notice,N]=useState('');
 const brief=[...messages.filter(m=>m.role==='user').map(m=>m.content),custom].filter(Boolean).join('\n').slice(0,14000);
 const prompt='FORMIA · BRIEFING DE PRODUÇÃO\n\nProjeto:\n'+(brief||'Descreva o projeto antes de gerar o briefing.')+'\n\nDireção artística:\n'+designRules+'\n'+selectSkills(brief)+'\n'+catalogSkills(brief)+'\n\nEntregue um HTML completo, responsivo de 320 a 1920 px, com CSS incorporado. Não invente depoimentos, preços, contatos ou resultados. Use imagens fornecidas ou marcadores honestos. Use animações por transform e opacity, respeitando prefers-reduced-motion. Não dependa de CDN ou bibliotecas pagas. Preserve conteúdo e mídia existentes. Teste a hierarquia, navegação e contraste antes de entregar. Retorne o arquivo pronto para importar no Formia.';
 function download(){const b=new Blob([prompt],{type:'text/plain;charset=utf-8'});const u=URL.createObjectURL(b);const a=document.createElement('a');a.href=u;a.download='formia-briefing.txt';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
 return <div className="studio-panel"><h3>Briefing para outra IA</h3><p>Use as skills do Formia com sua própria conta ChatGPT, Claude ou Codex, sem conectar uma API. Revise o conteúdo antes de compartilhar e importe o HTML gerado. Nenhuma mensagem é enviada automaticamente a outro serviço.</p><label>Informações adicionais<textarea value={custom} onChange={e=>C(e.target.value)} placeholder="Identidade visual, imagens, público e requisitos..."/></label><textarea aria-label="Briefing exportável" readOnly value={prompt}/><div className="tools"><button className="primary" onClick={()=>void navigator.clipboard.writeText(prompt).then(()=>N('Briefing copiado.')).catch(()=>N('Não foi possível copiar. Use o download.'))}>Copiar briefing</button><button onClick={download}>Baixar briefing</button></div>{notice&&<p role="status">{notice}</p>}</div>
}
