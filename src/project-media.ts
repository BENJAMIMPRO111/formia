import {extractFrames,insertSequence} from './frame-studio';
import type {Message,Reply} from './assistant';
export function isMotionRequest(text:string){return /(?:crie|criar|adicione|adicionar|gere|gerar|fa[cç]a|coloque|transforme|use|anime|animar)/i.test(text)&&/frame|anima|v[ií]deo|rolagem|scroll/i.test(text)}
export function isPhotoRequest(text:string){return /(?:use|usar|coloque|adicione|inserir|insira|aplique|troque|substitua)/i.test(text)&&/imagem|foto|fotografia|hero|banner/i.test(text)}
async function imageData(file:File){if(file.size>12*1024*1024||!/^image\/(jpeg|png|webp|gif|avif)$/.test(file.type))throw Error('Use uma imagem PNG, JPEG, WebP, GIF ou AVIF de até 12 MB.');
 const url=URL.createObjectURL(file);try{const img=new Image();img.src=url;await img.decode();const scale=Math.min(1,1600/Math.max(img.naturalWidth,img.naturalHeight));const c=document.createElement('canvas');c.width=Math.max(1,Math.round(img.naturalWidth*scale));c.height=Math.max(1,Math.round(img.naturalHeight*scale));const ctx=c.getContext('2d');if(!ctx)throw Error('Canvas indisponível.');ctx.drawImage(img,0,0,c.width,c.height);return c.toDataURL('image/webp',.86)}finally{URL.revokeObjectURL(url)}}
export async function insertPhoto(html:string,file:File){const data=await imageData(file),d=new DOMParser().parseFromString(html,'text/html');const target=d.querySelector('.brand-art,.art,main');if(!target)throw Error('Não encontrei uma área de imagem no site.');const img=d.createElement('img');img.src=data;img.alt=file.name.replace(/\.[^.]+$/,'').replace(/[-_]/g,' ');img.style.cssText='width:100%;height:100%;object-fit:cover;display:block;max-width:100%;';if(target.matches('.brand-art,.art'))target.replaceChildren(img);else target.append(img);return '<!doctype html>'+d.documentElement.outerHTML}
export async function routeMedia(messages:Message[],html:string|undefined,video:File|null,photo:File|null,conversationOnly:boolean,onProgress:(n:number)=>void,ask:()=>Promise<Reply>):Promise<Reply>{
 const last=messages.at(-1)?.content||'';
 if(!conversationOnly&&video&&isMotionRequest(last)){
  // When an explicit request is to build a site as well, generate the site first,
  // then add the local sequence; existing sites are edited in place.
  let base=html;if(!base&&/site|p[aá]gina|landing/i.test(last)){const r=await ask();if(r.action!=='build'||!r.html)return r;base=r.html}
  const sheet=await extractFrames(video,0,3,10,{x:0,y:0,w:100,h:100},onProgress);
  return {action:'build',html:insertSequence(base||'',sheet,!/loop|repeti|autoplay/i.test(last)),text:'Transformei o vídeo anexado em '+sheet.count+' frames compactados e inseri a sequência '+(!/loop|repeti|autoplay/i.test(last)?'controlada pela rolagem.':'em reprodução automática.')+' O vídeo foi processado localmente, sem API.'};
 }
 if(!conversationOnly&&photo&&isPhotoRequest(last)&&html)return {action:'build',html:await insertPhoto(html,photo),text:'Incorporei a imagem anexada ao site, com redimensionamento local. O restante foi preservado.'};
 const r=await ask();
 if(!conversationOnly&&photo&&isPhotoRequest(last)&&r.action==='build'&&r.html)return {...r,html:await insertPhoto(r.html,photo),text:r.text+' A imagem anexada foi incorporada localmente.'};
 return r;
}
