import DOMPurify from 'dompurify';
const raster=/^data:image\/(?:png|jpe?g|webp|gif|avif|svg\+xml);base64,[a-z0-9+/=]+$/i;
const validLink=(s:string)=>{try{const u=new URL(s);return ['https:','http:','mailto:','tel:'].includes(u.protocol)}catch{return /^#[\w:.-]*$/.test(s)||/^(?:\.\.?\/)?[a-z0-9_./-]+(?:#[\w:.-]+)?$/i.test(s)}};
export function editorCss(css:string,localOnly=true){
 // Preserve ordinary CSS, including responsive rules and keyframes. Remote stylesheets
 // and CSS loads are not executed inside the editor.
 return css.replace(/@import\s+(?:url\([^)]*\)|["'][^"']*["'])[^;]*;/gi,'')
 .replace(/url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)/gi,(_m,a,b,c)=>{const u=String(a??b??c??'').trim();return raster.test(u)||/^data:font\/(?:woff2?|ttf);base64,[a-z0-9+/=]+$/i.test(u)||(!localOnly&&validLink(u))?'url("'+u.replace(/["\\<>]/g,'')+'")':'none'})
 .replace(/<\/style/gi,'').replace(/expression\s*\([^)]*\)/gi,'').replace(/-moz-binding\s*:[^;}]*/gi,'');
}
export function prepareEditor(html:string){
 const d=new DOMParser().parseFromString(html,'text/html');
 const css=[...d.querySelectorAll('style')].map(s=>s.textContent||'').join('\n');
 const body=DOMPurify.sanitize(d.body.innerHTML,{FORBID_TAGS:['script','iframe','object','embed','link','meta','base','style','svg','math'],FORBID_ATTR:['srcset','action','formaction','ping','srcdoc','autofocus','is','poster'],ALLOW_DATA_ATTR:false});
 const clean=new DOMParser().parseFromString(body,'text/html');
 for(const el of [...clean.body.querySelectorAll('*')]){
  const src=el.getAttribute('src');if(src&&!raster.test(src)){if(validLink(src))el.setAttribute('data-formia-src',src);el.removeAttribute('src')}
  const href=el.getAttribute('href');if(href){if(validLink(href))el.setAttribute('data-formia-href',href);el.removeAttribute('href')}
  const style=el.getAttribute('style');if(style)el.setAttribute('style',editorCss(style,true));
  for(const attr of [...el.attributes])if(/^on/i.test(attr.name)||/^data-gjs-/i.test(attr.name))el.removeAttribute(attr.name);
 }
 return {body:clean.body.innerHTML,css:editorCss(css,true),originalCss:editorCss(css,false),title:d.title||'Formia',description:d.querySelector('meta[name="description"]')?.getAttribute('content')||'',lang:d.documentElement.lang||'pt-BR',bodyClass:d.body.className};
}
export function exportEditorBody(body:string){
 const clean=DOMPurify.sanitize(body,{FORBID_TAGS:['script','iframe','object','embed','link','meta','base'],FORBID_ATTR:['srcdoc','action','formaction','ping','srcset','is']});
 const d=new DOMParser().parseFromString(clean,'text/html');
 for(const el of [...d.body.querySelectorAll('*')]){
  const src=el.getAttribute('data-formia-src'),href=el.getAttribute('data-formia-href');
  if(src&&validLink(src))el.setAttribute('src',src);if(href&&validLink(href))el.setAttribute('href',href);
  el.removeAttribute('data-formia-src');el.removeAttribute('data-formia-href');
  const style=el.getAttribute('style');if(style)el.setAttribute('style',editorCss(style,false));
  for(const a of [...el.attributes])if(/^data-gjs-|^on/i.test(a.name))el.removeAttribute(a.name);
 }
 return d.body.innerHTML;
}
export function safePreview(html:string){
 // This preview is additionally sandboxed without scripts or forms.
 const d=new DOMParser().parseFromString(html,'text/html');
 d.querySelectorAll('script,iframe,object,embed,base,meta[http-equiv],link[rel="stylesheet"]').forEach(el=>el.remove());
 const policy=d.createElement('meta');policy.httpEquiv='Content-Security-Policy';policy.content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:; form-action 'none'; base-uri 'none'";d.head.prepend(policy);
 return '<!doctype html>'+d.documentElement.outerHTML;
}
