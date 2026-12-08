"""Record explicit browser interactions. Never capture password or identity fields."""
import time
from .core import approved_url, validate

SCRIPT = r"""
(() => {
 if(window.top!==window)return;
 const css=el=>{
   if(el.id && document.querySelectorAll('#'+CSS.escape(el.id)).length===1)return '#'+CSS.escape(el.id);
   const parts=[];
   while(el&&el.nodeType===1){
     let p=el.localName;
     if(el.parentElement){
       const siblings=[...el.parentElement.children].filter(x=>x.localName===p);
       if(siblings.length>1)p+=':nth-of-type('+(siblings.indexOf(el)+1)+')';
     }
     parts.unshift(p);el=el.parentElement;
   }
   return parts.join(' > ');
 };
 const sensitive=el=>{
   const s=[el.type,el.name,el.id,el.autocomplete].join(' ').toLowerCase();
   return /password|passwd|secret|token|otp|one-time|cc-|credit|card|email|tel|username|login|file|hidden/.test(s)||el.closest('[contenteditable="true"]');
 };
 const emit=x=>{try{window.formiaCapture(x).catch(()=>{});}catch(_){}};
 document.addEventListener('click',e=>{
   if(!e.isTrusted)return;
   const el=e.target.closest('button,a,input,textarea,select,label,[role="button"],[role="checkbox"]')||e.target;
   if(!el||sensitive(el)||['TEXTAREA','SELECT'].includes(el.tagName))return;
   if(el.tagName==='INPUT'&&!['button','submit','reset','checkbox','radio'].includes(el.type))return;
   emit({action:'click',selector:css(el)});
 },true);
 document.addEventListener('change',e=>{
   if(!e.isTrusted)return;const el=e.target;
   if(!el||sensitive(el))return;
   if(el.tagName==='SELECT'&&!el.multiple)emit({action:'select',selector:css(el),value:el.value});
   if(el.tagName==='TEXTAREA'||(el.tagName==='INPUT'&&['text','search','url','number'].includes(el.type)))
      emit({action:'fill',selector:css(el),value:el.value});
 },true);
 document.addEventListener('keydown',e=>{
   const el=e.target;
   if(!e.isTrusted||e.key!=='Enter'||sensitive(el))return;
   if(el.tagName==='INPUT'&&['text','search','url','number'].includes(el.type)){
     emit({action:'fill',selector:css(el),value:el.value});
     emit({action:'press',selector:css(el),key:'Enter'});
   }
 },true);
})();
"""

def record(url, hosts, stop, on_step, timeout=600):
    from playwright.sync_api import sync_playwright
    approved_url(url,hosts)
    steps=[{"action":"open","url":url}]
    on_step(steps[0])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=False)
        try:
            context=browser.new_context(accept_downloads=False)
            def guard(route):
                if route.request.is_navigation_request():
                    try: approved_url(route.request.url,hosts)
                    except ValueError: route.abort();return
                route.continue_()
            context.route("**/*",guard)
            page=context.new_page()
            def capture(source,data):
                if stop.is_set() or len(steps)>=100 or source["page"]!=page or source["frame"]!=page.main_frame:return
                try:
                    approved_url(page.url,hosts)
                    if not isinstance(data,dict) or data.get("action") not in ("click","fill","select","press"):return
                    if data["action"]=="press" and data.get("key")!="Enter":return
                    validate({"name":"record","hosts":hosts,"steps":[data]})
                    if steps[-1]==data:return
                    steps.append(data);on_step(data)
                except (ValueError,TypeError,KeyError):return
            page.expose_binding("formiaCapture",capture)
            page.add_init_script(SCRIPT)
            page.goto(url,wait_until="domcontentloaded",timeout=15000)
            started=time.monotonic()
            while not stop.is_set() and not page.is_closed() and time.monotonic()-started<timeout and len(steps)<100:
                page.wait_for_timeout(150)
        finally:
            browser.close()
    return steps
