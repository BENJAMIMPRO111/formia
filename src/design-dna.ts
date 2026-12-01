// Deterministic, dependency-free layout compiler. Models describe content, not CSS boilerplate.
export type Profile='editorial'|'restaurant'|'product'|'portfolio'|'business'|'software'|'education';
export type DesignPlan={profile:Profile;brand:string;headline:string;description:string;cta:string;sections:{title:string;description:string;items?:{title:string;description:string}[]}[];tone?:'light'|'dark';accent?:string};
export const profiles:Record<Profile,{bg:string;fg:string;accent:string;heading:string;layout:string;label:string}>={
 editorial:{bg:'#f4f0e7',fg:'#24231e',accent:'#92553d',heading:'Georgia,serif',layout:'split',label:'Editorial'},
 restaurant:{bg:'#f6efe4',fg:'#2a211a',accent:'#963e2b',heading:'Georgia,serif',layout:'split',label:'Gastronomia'},
 product:{bg:'#171716',fg:'#f5f2eb',accent:'#b9a080',heading:'system-ui,sans-serif',layout:'stage',label:'Produto'},
 portfolio:{bg:'#faf9f6',fg:'#161716',accent:'#405c49',heading:'Georgia,serif',layout:'center',label:'Portfólio'},
 business:{bg:'#f3f6f4',fg:'#14251f',accent:'#24594b',heading:'system-ui,sans-serif',layout:'split',label:'Serviços'},
 software:{bg:'#f7f8fc',fg:'#192035',accent:'#3359b0',heading:'system-ui,sans-serif',layout:'center',label:'Tecnologia'},
 education:{bg:'#f8f5ed',fg:'#242c32',accent:'#315e75',heading:'Georgia,serif',layout:'split',label:'Educação'}
};
export function esc(s:unknown){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!))}
const clip=(s:unknown,max:number)=>typeof s==='string'?s.trim().slice(0,max):'';
export function normalizePlan(value:unknown):DesignPlan{
 if(!value||typeof value!=='object')throw Error('Plano de design inválido.');
 const p=value as Record<string,unknown>;
 const profile=typeof p.profile==='string'&&Object.prototype.hasOwnProperty.call(profiles,p.profile)?p.profile as Profile:'editorial';
 const sections=(Array.isArray(p.sections)?p.sections:[]).slice(0,6).flatMap(raw=>{
  if(!raw||typeof raw!=='object')return [];
  const s=raw as Record<string,unknown>;const title=clip(s.title,90);
  if(!title)return [];
  const items=(Array.isArray(s.items)?s.items:[]).slice(0,6).flatMap(i=>{if(!i||typeof i!=='object')return [];const x=i as Record<string,unknown>;return clip(x.title,80)?[{title:clip(x.title,80),description:clip(x.description,320)}]:[]});
  return [{title,description:clip(s.description,550),items}];
 });
 return {profile,brand:clip(p.brand,90)||'Seu projeto',headline:clip(p.headline,160)||'Uma nova perspectiva.',description:clip(p.description,600),cta:clip(p.cta,50)||'Conheça',sections:sections.length?sections:[{title:'Sobre',description:'Insira as informações reais do projeto.'}],tone:p.tone==='dark'?'dark':p.tone==='light'?'light':undefined,accent:typeof p.accent==='string'&&/^#[0-9a-f]{6}$/i.test(p.accent)?p.accent:undefined};
}
export function renderPlan(value:unknown){
 const p=normalizePlan(value),t=profiles[p.profile],dark=p.tone==='dark'||(p.tone!=='light'&&p.profile==='product');
 const bg=dark?'#171716':p.profile==='product'?'#f5f2eb':t.bg,fg=dark?'#f5f2eb':p.profile==='product'?'#171716':t.fg,accent=p.accent||t.accent;
 const nav=p.sections.map((s,i)=>'<a href="#section-'+i+'">'+esc(s.title)+'</a>').join('');
 const sections=p.sections.map((s,i)=>'<section class="section" id="section-'+i+'"><div class="section-intro"><span class="eyebrow">'+String(i+1).padStart(2,'0')+'</span><h2>'+esc(s.title)+'</h2>'+(s.description?'<p>'+esc(s.description)+'</p>':'')+'</div>'+((s.items?.length||0)?'<div class="items">'+s.items!.map(x=>'<article><h3>'+esc(x.title)+'</h3><p>'+esc(x.description)+'</p></article>').join('')+'</div>':'')+'</section>').join('');
 const art='<div class="brand-art" aria-label="Área visual editável da marca"><span>'+esc(p.brand.slice(0,1).toUpperCase())+'</span><small>'+esc(t.label)+' · '+esc(p.brand)+'</small></div>';
 const css=`:root{--bg:${bg};--fg:${fg};--accent:${accent};--gutter:clamp(20px,6vw,88px);--heading:${t.heading}}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,sans-serif}a{color:inherit;text-decoration:none}a:focus-visible{outline:2px solid var(--accent);outline-offset:5px}header,main,.section,footer{padding-inline:var(--gutter)}header{min-height:78px;display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap;border-bottom:1px solid #8884;padding-block:18px}header strong{font-size:20px;letter-spacing:-.035em}nav{display:flex;flex-wrap:wrap;gap:clamp(12px,2vw,28px);font-size:14px}.hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);align-items:center;gap:clamp(24px,6vw,96px);padding-block:clamp(44px,8vw,120px);min-height:72vh}.hero.center{grid-template-columns:1fr;text-align:center}.hero.center .hero-copy{max-width:950px;margin:auto}.hero.center .brand-art{max-height:300px;aspect-ratio:16/5}.hero.stage .brand-art{aspect-ratio:1}.eyebrow{font-size:11px;letter-spacing:.15em;text-transform:uppercase;font-weight:600;color:var(--accent)}h1,h2,h3{font-family:var(--heading);line-height:1.05;letter-spacing:-.045em;font-weight:500;overflow-wrap:anywhere}h1{font-size:clamp(42px,7.6vw,112px);margin:18px 0 24px}h2{font-size:clamp(32px,5vw,68px);margin:12px 0 18px}h3{font-size:24px;margin:0 0 10px}p{max-width:65ch;margin:0 0 18px;overflow-wrap:anywhere}.hero.center p{margin-inline:auto}.cta{display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--fg);background:var(--fg);color:var(--bg);padding:14px 24px;border-radius:3px;font-weight:600}.brand-art{aspect-ratio:4/5;min-height:160px;background:var(--accent);color:#fff;display:grid;place-items:center;position:relative;overflow:hidden}.brand-art span{font:clamp(80px,14vw,230px)/1 Georgia,serif;opacity:.9}.brand-art small{position:absolute;left:20px;bottom:20px;letter-spacing:.12em;text-transform:uppercase;font-size:10px}.section{padding-block:clamp(56px,9vw,125px);border-top:1px solid #8884;display:grid;gap:32px}.section-intro{max-width:760px}.items{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:30px}.items article{border-top:1px solid #8886;padding-top:22px}footer{padding-block:32px;border-top:1px solid #8884}.hero-copy{animation:formia-enter .6s ease-out both}@keyframes formia-enter{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}@media(max-width:700px){header{align-items:flex-start}.hero{grid-template-columns:1fr;min-height:0}.hero .brand-art{aspect-ratio:4/3}.hero.center .brand-art{aspect-ratio:16/9}}@media(prefers-reduced-motion:reduce){*{animation:none!important;scroll-behavior:auto!important}}`;
 return '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="'+esc(p.description)+'"><title>'+esc(p.brand)+'</title><style>'+css+'</style></head><body><header><strong>'+esc(p.brand)+'</strong><nav aria-label="Navegação">'+nav+'</nav></header><main class="hero '+t.layout+'"><div class="hero-copy"><span class="eyebrow">'+esc(p.brand)+'</span><h1>'+esc(p.headline)+'</h1><p>'+esc(p.description)+'</p><a class="cta" href="#section-0">'+esc(p.cta)+'</a></div>'+art+'</main>'+sections+'<footer>'+esc(p.brand)+'</footer></body></html>';
}
export function outline(html:string){
 const d=new DOMParser().parseFromString(html,'text/html');
 return [...d.querySelectorAll('header,main,section,footer,h1,h2,h3,p,a,button,img')].slice(0,70).map((e,i)=>({tag:e.tagName.toLowerCase(),id:e.id||undefined,class:e.getAttribute('class')?.slice(0,100),text:e.textContent?.trim().replace(/\s+/g,' ').slice(0,110),index:i})).map(x=>JSON.stringify(x)).join('\n');
}
export type Patch={selector:string;text?:string;style?:Record<string,string>};
const props=new Set(['color','background-color','font-size','font-weight','font-family','line-height','letter-spacing','padding','margin','gap','width','height','max-width','border-radius','text-align','display','justify-content','align-items','grid-template-columns','--accent','--bg','--fg']);
export function applyPatches(html:string,patches:unknown){
 if(!Array.isArray(patches)||patches.length>12)throw Error('Alterações inválidas.');
 const d=new DOMParser().parseFromString(html,'text/html');let count=0;
 for(const p of patches as Patch[]){
  if(!p||typeof p.selector!=='string'||p.selector.length>150)continue;
  let nodes:Element[];try{nodes=[...d.querySelectorAll(p.selector)].slice(0,30)}catch{continue}
  for(const n of nodes){if(!(n instanceof HTMLElement)||['SCRIPT','STYLE','META','LINK','IFRAME'].includes(n.tagName))continue;
   if(typeof p.text==='string'&&p.text.length<2000&&n.children.length===0){n.textContent=p.text;count++}
   for(const [key,value] of Object.entries(p.style||{})){if(props.has(key)&&typeof value==='string'&&value.length<180&&!/[;{}<>\\]|url\s*\(|expression\s*\(/i.test(value)){n.style.setProperty(key,value);count++}}
  }
 }
 if(!count)throw Error('Nenhum elemento compatível encontrado; o site foi preservado.');
 return '<!doctype html>'+d.documentElement.outerHTML;
}
