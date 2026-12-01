// Local composition and motion pass. No external runtime, no invented business data.
// Animation choices follow the public Motion AI Kit guidance: transform/opacity,
// brief state transitions, progressive enhancement and reduced motion.
import type {Reply,Message} from './assistant';
import {inspectHtml} from './skills';
const promptText=(messages:Message[])=>messages.filter(m=>m.role==='user').map(m=>m.content).join('\n');
export function explicitMotion(text:string){return /\b(anima[cç][aã]o|anima[cç][oõ]es|animar|animado|cinematogr[aá]fic[oa]|parallax|scroll|rolagem|motion)\b/i.test(text)&&!/sem (anima|movimento)|n[aã]o (adicione|coloque|quero) anima/i.test(text)}
const common=String.raw;
const baseCss=common`
:root{--formia-radius:8px}
body{overflow-wrap:break-word}
.hero{isolation:isolate}
.hero-copy{max-width:780px}
.hero .cta,.section a:not(.nav-link){transition:background-color .18s,color .18s,transform .18s}
.hero .cta:hover{transform:translateY(-2px)}
.items article{min-width:0}
.items article p{line-height:1.65}
.items article h3{line-height:1.2}
.section{scroll-margin-top:24px}
footer{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
@media(max-width:700px){header{min-height:0}header nav{width:100%}header nav a{padding:5px 0}.hero{gap:28px;padding-block:40px 52px}.section{padding-block:44px}.items{gap:19px}.items article{padding-top:14px}.brand-art>div{max-width:300px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}
`;
const styles:Record<string,string>={
 restaurant:common`
body{--gutter:clamp(20px,6vw,84px)}header strong{font-family:Georgia,serif;font-size:24px}
.hero h1{font-size:clamp(40px,6.6vw,94px)}
.art-restaurant{border-radius:48% 48% 12px 12px;min-height:0}
.section:nth-of-type(2){background:color-mix(in srgb,var(--accent) 7%,var(--bg))}
.items article{border-top:1px solid var(--accent);padding:20px 2px}
.items article h3{font-size:clamp(21px,2.4vw,30px)}
`,
 portfolio:common`
.hero.center{text-align:left;grid-template-columns:minmax(0,1fr) minmax(0,.82fr)}
.hero.center .hero-copy{margin:0}.hero.center p{margin-inline:0}.hero.center .brand-art{max-height:none;aspect-ratio:1.15}
.hero h1{font-size:clamp(42px,7.4vw,104px)}
.items{grid-template-columns:repeat(3,minmax(0,1fr))}
.items article{padding:20px 0;border-top:1px solid #8885}
.items article:nth-child(2){padding-top:42px}
@media(max-width:700px){.hero.center{grid-template-columns:1fr}.hero.center .brand-art{aspect-ratio:1.4}.items{grid-template-columns:1fr}.items article:nth-child(2){padding-top:20px}}
`,
 product:common`
.hero.stage{grid-template-columns:minmax(0,.8fr) minmax(0,1fr)}
.hero.stage .brand-art{border-radius:18px}
.hero h1{font-size:clamp(42px,6.5vw,94px)}
.section:nth-of-type(2){background:color-mix(in srgb,var(--accent) 12%,var(--bg))}
@media(max-width:700px){.hero.stage{grid-template-columns:1fr}}
`,
 software:common`
.hero.center .brand-art{max-width:1050px;width:100%;margin:auto;min-height:250px;aspect-ratio:2.8;border-radius:16px}
.hero.center .hero-copy{max-width:820px}.hero h1{font-size:clamp(40px,6.4vw,88px)}
.items article{background:color-mix(in srgb,var(--accent) 4%,var(--bg));border:1px solid #8883;padding:24px;border-radius:12px}
@media(max-width:700px){.hero.center .brand-art{min-height:190px;aspect-ratio:1.6}}
`,
 business:common`
.hero h1{font-size:clamp(42px,6.5vw,88px)}.brand-art{border-radius:4px}
.section:nth-of-type(even){background:color-mix(in srgb,var(--accent) 5%,var(--bg))}
`
};
const motions=common`
@keyframes formia-enter-pro{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}
@keyframes formia-reveal-pro{from{opacity:.42;transform:translateY(28px)}to{opacity:1;transform:none}}
@keyframes formia-art-pro{from{transform:scale(.93) translateY(12px)}to{transform:none}}
@media(prefers-reduced-motion:no-preference){
 .hero-copy{animation:formia-enter-pro .75s cubic-bezier(.22,.61,.36,1) both}
 .brand-art>div{animation:formia-art-pro .9s cubic-bezier(.22,.61,.36,1) both}
 @supports(animation-timeline:view()){
 .section-intro,.items article{animation:formia-reveal-pro linear both;animation-timeline:view();animation-range:entry 0% entry 75%}
 .brand-art>div{animation:formia-art-pro linear both;animation-timeline:view();animation-range:entry 0% cover 55%}
 }
}
`;
export function polishSite(reply:Reply,messages:Message[],existing?:string):Reply{
 if(reply.action!=='build'||!reply.html)return reply;
 // Never rewrite an imported template or an existing site on unrelated requests.
 const d=new DOMParser().parseFromString(reply.html,'text/html');
 const profile=[...d.querySelectorAll('.brand-art')].flatMap(e=>[...e.classList]).find(c=>c.startsWith('art-'))?.slice(4);
 const text=promptText(messages),last=messages.at(-1)?.content||'';
 const newSite=!existing;
 if(newSite&&profile&&!d.getElementById('formia-design-pass')){
   const style=d.createElement('style');style.id='formia-design-pass';style.textContent=baseCss+(styles[profile]||'');d.head.append(style);
 }
 if((newSite&&explicitMotion(text))||(!newSite&&explicitMotion(last)&&/\b(adicione|melhore|crie|coloque|aplique|fa[cç]a|mude)\b/i.test(last))){
  if(!d.getElementById('formia-motion-pro')&&d.querySelector('.hero,.section,.brand-art')){
   const style=d.createElement('style');style.id='formia-motion-pro';style.textContent=motions;d.head.append(style);
  }
 }
 if(newSite){
   if(!d.documentElement.lang)d.documentElement.lang='pt-BR';
   if(!d.querySelector('meta[name=viewport]')){const m=d.createElement('meta');m.name='viewport';m.content='width=device-width, initial-scale=1';d.head.append(m)}
   if(!d.title)d.title='Projeto Formia';
   for(const img of Array.from(d.images)){if(!img.hasAttribute('alt'))img.alt='';if(!img.closest('.hero'))img.loading='lazy';img.decoding='async'}
 }
 const html='<!doctype html>'+d.documentElement.outerHTML;
 const issues=newSite?inspectHtml(html):[];
 return {...reply,html,text:reply.text+(issues.length&&!reply.text.includes('revisão')?'\n\nRevisão estrutural: '+issues.join('; '):'')};
}
