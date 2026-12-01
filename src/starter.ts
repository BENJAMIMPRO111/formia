// Local starter generator. No AI service is called by this module.
export const templates = [
 {id:'editorial',name:'Editorial',description:'Tipografia marcante e composição editorial.',bg:'#f4f0e9',fg:'#25221f',accent:'#8f3925'},
 {id:'product',name:'Produto',description:'Apresentação de produto com movimento.',bg:'#151515',fg:'#fafafa',accent:'#dbb57f'},
 {id:'portfolio',name:'Portfólio',description:'Layout minimalista para trabalhos criativos.',bg:'#ffffff',fg:'#111111',accent:'#555555'}
];
const escape=(s:string)=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
export function starter(name:string,prompt:string,kind='editorial'){
 const t=templates.find(x=>x.id===kind)||templates[0];
 const title=escape(name),desc=escape(prompt);
 return `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${title}</title><style>*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:${t.bg};color:${t.fg};font-family:system-ui,sans-serif}header{display:flex;justify-content:space-between;align-items:center;padding:24px 6vw;border-bottom:1px solid currentColor}a{color:inherit}main{padding:8vw 6vw}h1{font-size:clamp(48px,9vw,140px);line-height:.94;letter-spacing:-.075em;max-width:12ch;margin:0 0 36px;overflow-wrap:anywhere}p{max-width:65ch;line-height:1.7}section{min-height:55vh;padding:8vw 6vw;border-top:1px solid currentColor}.cta{display:inline-block;background:${t.accent};color:white;text-decoration:none;padding:15px 24px;border-radius:5px;margin-top:20px}.hero{animation:appear .7s ease-out both}@keyframes appear{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}@media(prefers-reduced-motion:reduce){*{animation:none!important;scroll-behavior:auto!important}}footer{padding:30px 6vw}</style></head><body><header><strong>${title}</strong><a href="#sobre">Sobre</a></header><main class="hero"><h1>${title}</h1><p>${desc}</p><a class="cta" href="#sobre">Conheça o projeto</a></main><section id="sobre"><h2>Sobre</h2><p>Edite esta seção para apresentar sua marca e seus produtos.</p></section><footer>${title}</footer></body></html>`;
}
export function downloadHtml(name:string,html:string){
 const url=URL.createObjectURL(new Blob([html],{type:'text/html;charset=utf-8'}));
 const a=document.createElement('a');a.href=url;a.download=(name.replace(/[^a-zA-Z0-9_-]/g,'-').slice(0,60)||'formia')+'.html';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
