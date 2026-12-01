import {test,expect,type Page} from '@playwright/test';
const fixture='GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibUKHgQJChYECGFOAZwEAAAAAAAOOEU2bdLpNu4tTq4QVSalmU6yBoU27i1OrhBZUrmtTrIHWTbuMU6uEElTDZ1OsggEjTbuMU6uEHFO7a1OsggN47AEAAAAAAABZAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAVSalmsCrXsYMPQkBNgIxMYXZmNjEuNy4xMDNXQYxMYXZmNjEuNy4xMDNEiYhAl3AAAAAAABZUrmvIrgEAAAAAAAA/14EBc8WIrqxgWgjoAq+cgQAitZyDdW5kiIEAhoVWX1ZQOIOBASPjg4QJ7yGq4JCwgWC6gUCagQJVsIRVuYEBElTDZ/tzc59jwIBnyJlFo4dFTkNPREVSRIeMTGF2ZjYxLjcuMTAzc3PWY8CLY8WIrqxgWgjoAq9nyKFFo4dFTkNPREVSRIeUTGF2YzYxLjE5LjEwMSBsaWJ2cHhnyKFFo4hEVVJBVElPTkSHkzAwOjAwOjAxLjUwMDAwMDAwMAAfQ7Z1Qc/ngQCjQNGBAACAsAgAnQEqYABAAABHCIWFiIWEiAICAvVVC/gP4A9JoQP4A/rM2QG+Af0B3ispAH8AX6aJAK4nTQHsh9AMH1sUPcKhiupolOWc3qu5czMxoP7//qPNZ/yYf/Rb/+iRhA3/oIsvf86lqSGgv4lT2sf5//qjP/bb/7bf6iuh+oo6qmM1mSl8LcvlPEsrPPj/NHdZnwvZoqeR6cNACgAY61v//Fy+3EPf+TevAvd+jkxQc6X6tFBDe8wAUuB/+Gnb+5O/GUB5dX1BjMABUvfSAKOpgQCnADECAAEQEAAYABwxB/QABQiJeB+gDOuoAhrAC+gBZGSuvW/FQACjnYEBTQDxAQABEBAAGAAaOC/0AEAoOmoYmL4/IAAAo5uBAfQA8QEAARAQABgAGTAv9AAh8PhgymZ4AACjm4ECmwDxAQABEBAAGAAZMC/0ACHw+GDMB0AAAKObgQNBAPEBAAEQEAAYABkwL/QAIfD4YMpmeAAAo5uBA+gA8QEAARAQABgAGTAv9AAh8PhgzAdAAACjm4EEjwDxAQABEBAUYABkwL/QAIfD4YDKZngAAKObgQU1APEBAAEQEAAYABkwL/QAIfD4YMwHQAAAHFO7a5G7j7OBALeK94EB8YIBo/CBAw==';
async function start(page:Page,text:string){await page.goto('/');await page.getByLabel('Mensagem',{exact:true}).fill(text);await page.getByRole('button',{name:'Enviar mensagem',exact:true}).click()}
async function follow(page:Page,text:string){await page.getByPlaceholder('Converse sobre seu projeto...').fill(text);await page.getByRole('button',{name:'Enviar mensagem',exact:true}).click()}
const preview=(page:Page)=>page.frameLocator('iframe[title="Prévia isolada do site"]');
test('offline greeting is a conversation, not a website',async({page})=>{const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));await start(page,'oi');await expect(page.locator('.message.assistant')).toContainText('Olá! Podemos conversar');await expect(page.locator('iframe[title="Prévia isolada do site"]')).toHaveCount(0);expect(errors).toEqual([])});
test('offline creates, edits and persists an actual responsive page',async({page})=>{await start(page,'Crie um site para uma hamburgueria chamada Aurora.');await expect(preview(page).getByRole('heading',{name:'Uma experiência para compartilhar.'})).toBeVisible();await follow(page,'Mude a cor de destaque para #112233');await expect(page.locator('.message.assistant').last()).toContainText('Cor de destaque atualizada');await expect.poll(()=>preview(page).locator('html').evaluate(e=>getComputedStyle(e).getPropertyValue('--accent').trim())).toBe('#112233');await page.getByRole('button',{name:'Desktop',exact:true}).click();await expect.poll(()=>preview(page).locator('html').evaluate(e=>e.scrollWidth)).toBeLessThanOrEqual(377);await page.reload();await page.locator('.projectlist button').filter({hasText:'Crie um site para uma hamburgueria'}).click();await expect.poll(()=>preview(page).locator('html').evaluate(e=>getComputedStyle(e).getPropertyValue('--accent').trim())).toBe('#112233')});
test('template opens editable page and local vision checks five widths',async({page})=>{await page.goto('/');await page.locator('nav').getByRole('button',{name:'Templates',exact:true}).click();await page.locator('.templategrid article').filter({has:page.getByRole('heading',{name:'Gastronomia',exact:true})}).getByRole('button',{name:'Usar template'}).click();await expect(preview(page).getByRole('heading',{name:'Uma experiência para compartilhar.'})).toBeVisible();await page.getByRole('button',{name:'Auditar',exact:true}).click();await page.getByRole('button',{name:'Auditar cinco resoluções'}).click();await expect(page.locator('.audit-row')).toHaveCount(5);await expect(page.locator('.audit-row').first()).toContainText('320px');await expect(page.locator('.audit-row').first()).toContainText('Sem overflow')});
test('local video is decoded into frames and appended without replacing the existing site',async({page})=>{await start(page,'Crie um site para uma hamburgueria chamada Aurora.');await expect(preview(page).getByRole('heading',{name:'Uma experiência para compartilhar.'})).toBeVisible();await page.getByLabel('Anexar vídeo',{exact:true}).setInputFiles({name:'fixture.webm',mimeType:'video/webm',buffer:Buffer.from(fixture,'base64')});await follow(page,'Adicione uma animação por frames do vídeo na rolagem');await expect(page.locator('.message.assistant').last()).toContainText('Transformei o vídeo anexado');await expect(preview(page).locator('.formia-sequence')).toHaveCount(1);await expect(preview(page).getByRole('heading',{name:'Uma experiência para compartilhar.'})).toBeVisible();const bg=await preview(page).locator('.formia-sequence').evaluate(e=>getComputedStyle(e).backgroundImage);expect(bg).toContain('data:image/')});
test('small viewport has no application-level horizontal overflow',async({page})=>{await page.setViewportSize({width:640,height:480});await page.goto('/');await expect(page.getByLabel('Mensagem',{exact:true})).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(640)});
test('conversation mode cannot generate a site',async({page})=>{await page.goto('/');await page.getByRole('button',{name:'Assistente',exact:true}).click();await page.getByLabel('Mensagem',{exact:true}).fill('Crie um site para uma empresa');await page.getByRole('button',{name:'Enviar mensagem',exact:true}).click();await expect(page.locator('.message.assistant')).toBeVisible();await expect(page.locator('iframe[title="Prévia isolada do site"]')).toHaveCount(0)});

test('conversation management: rename, lock, archive, restore, and delete',async({page})=>{
 await start(page,'oi');
 await expect(page.locator('.chathead h3')).toHaveText('Nova conversa');
 await page.locator('.chathead').getByRole('button',{name:'Opções de Nova conversa'}).click();
 page.once('dialog',d=>d.accept('Meu projeto'));
 await page.getByRole('button',{name:'Renomear',exact:true}).click();
 await expect(page.locator('.chathead h3')).toHaveText('Meu projeto');
 const menu=()=>page.locator('.chathead').getByRole('button',{name:'Opções de Meu projeto'}).click();
 await menu();await page.getByRole('button',{name:'Bloquear edição',exact:true}).click();
 await expect(page.getByPlaceholder('Converse sobre seu projeto...')).toBeDisabled();
 await menu();await page.getByRole('button',{name:'Desbloquear edição',exact:true}).click();
 await expect(page.getByPlaceholder('Converse sobre seu projeto...')).toBeEnabled();
 await menu();await page.getByRole('button',{name:'Arquivar',exact:true}).click();
 await expect(page.locator('.history-title').filter({hasText:'Meu projeto'})).toHaveCount(0);
 await page.getByRole('button',{name:'Arquivadas',exact:true}).click();
 await page.locator('.history-title').filter({hasText:'Meu projeto'}).click();
 await menu();await page.getByRole('button',{name:'Desarquivar',exact:true}).click();
 await page.getByRole('button',{name:'Voltar',exact:true}).click();
 await expect(page.locator('.history-title').filter({hasText:'Meu projeto'})).toBeVisible();
 await menu();page.once('dialog',d=>d.accept());await page.getByRole('button',{name:'Excluir',exact:true}).click();
 await expect(page.locator('.history-title').filter({hasText:'Meu projeto'})).toHaveCount(0);
});
test('offline briefing leads to a real page after confirmation',async({page})=>{
 await start(page,'Quero criar um site de hamburgueria');
 // Explicit creation is allowed immediately; the planning form is exercised separately.
 await page.getByRole('button',{name:'Novo projeto',exact:true}).click();
 await page.getByLabel('Mensagem',{exact:true}).fill('Estou pensando em um site de hamburgueria');
 await page.getByRole('button',{name:'Enviar mensagem',exact:true}).click();
 await expect(page.locator('.message.assistant').last()).toContainText('nome da marca');
 await follow(page,'Brasa do Norte');
 await expect(page.locator('.message.assistant').last()).toContainText('Quer que eu crie agora?');
 await follow(page,'sim');
 await expect(preview(page).getByRole('heading',{name:'Uma experiência para compartilhar.'})).toBeVisible();
 await expect(preview(page).locator('header strong')).toHaveText('Brasa do Norte');
});
test('cloud congestion is recoverable without a paid request',async({page})=>{
 await page.addInitScript(()=>{localStorage.setItem('formia.provider.v8',JSON.stringify('openrouter'));localStorage.setItem('formia.model.v8',JSON.stringify('openrouter/free'));(window as any).__TAURI_INTERNALS__={invoke:async(cmd:string)=>{if(cmd==='ask_ai')throw 'OPENROUTER_BUSY: temporarily rate limited';throw Error('Unmocked command '+cmd)}}});
 await start(page,'Crie um site para uma hamburgueria chamada Aurora.');
 await expect(page.locator('.message.assistant').last()).toContainText('O modelo gratuito está congestionado.');
 await expect(preview(page).getByRole('heading',{name:'Uma experiência para compartilhar.'})).toBeVisible();
});
test('hardware recommendation and real progress UI contract',async({page})=>{
 await page.addInitScript(()=>{
  const callbacks:Record<number,(value:unknown)=>void>={};let next=0;
  (window as any).__TAURI_INTERNALS__={transformCallback:(cb:(v:unknown)=>void)=>{callbacks[++next]=cb;return next},invoke:async(cmd:string,args:any)=>{
   if(cmd==='hardware_profile')return {ram:8*1024**3,available:4*1024**3,cpu:'Test CPU',threads:4,model:'qwen2.5:1.5b'};
   if(cmd==='native_models')return [];
   if(cmd==='plugin:event|listen')return 1;
   if(cmd==='setup_native_ai'){for(const cb of Object.values(callbacks))cb({payload:{stage:'download',message:'pulling model',completed:50,total:100,elapsed:2}});await new Promise(r=>setTimeout(r,1200));return args.id}
   return undefined;
  }};
 });
 await page.goto('/');await page.getByRole('button',{name:'Ativar IA local',exact:true}).click();
 await expect(page.getByRole('dialog')).toContainText('Test CPU');
 await expect(page.getByRole('dialog')).toContainText('8,0 GB');
 await page.getByRole('button',{name:'Instalar e usar modelo'}).click();
 await expect(page.locator('.install-progress')).toContainText('50%');
 await expect(page.locator('.install-progress')).toContainText('100%');
 await expect(page.getByLabel('Modelo de inteligência artificial').first()).toHaveValue('native');
});
test('share exports a static conversation without publishing',async({page})=>{
 await start(page,'oi');await page.locator('.chathead').getByRole('button',{name:'Opções de Nova conversa'}).click();
 await page.getByRole('button',{name:'Compartilhar',exact:true}).click();
 await expect(page.getByRole('dialog',{name:'Compartilhar conversa'})).toBeVisible();
 const download=page.waitForEvent('download');await page.getByRole('button',{name:'Baixar conversa HTML'}).click();
 expect((await download).suggestedFilename()).toMatch(/\.html$/);
});

test('upstream gallery opens an actual licensed portfolio template',async({page})=>{
 await page.goto('/');await page.locator('nav').getByRole('button',{name:'Templates',exact:true}).click();
 const card=page.locator('.templategrid article').filter({hasText:'Portfólio editorial'});await expect(card).toBeVisible();
 await card.getByRole('button',{name:'Usar template'}).click();
 await expect(preview(page).locator('h1')).toBeVisible();
 await expect(preview(page).locator('img').first()).toHaveAttribute('src',/^data:image\/svg\+xml;base64,/);
});

test('site creation includes structured sample content, specified accent and accessible scroll animation',async({page})=>{
 await start(page,'Crie um site cinematográfico de hamburgueria chamada Brasa. Use #aabbcc.');
 await expect(preview(page).getByRole('heading',{name:'Uma experiência para compartilhar.'})).toBeVisible();
 await expect(preview(page).locator('#formia-design-pass')).toHaveCount(1);
 await expect(preview(page).locator('#formia-motion-pro')).toHaveCount(1);
 await expect(preview(page).locator('.items article')).toHaveCount(3);
 await expect(preview(page).getByRole('heading',{name:'Hambúrgueres'})).toBeVisible();
 await expect.poll(()=>preview(page).locator('html').evaluate(e=>getComputedStyle(e).getPropertyValue('--accent').trim())).toBe('#aabbcc');
 await page.emulateMedia({reducedMotion:'reduce'});
 await expect.poll(()=>preview(page).locator('.hero-copy').evaluate(e=>getComputedStyle(e).animationName)).not.toBe('formia-enter-pro');
});
test('project versions preserve the previous site and allow restoring after reload',async({page})=>{
 await start(page,'Crie um site para uma hamburgueria chamada Aurora.');
 await expect(preview(page).getByRole('heading',{name:'Uma experiência para compartilhar.'})).toBeVisible();
 const color=await preview(page).locator('html').evaluate(e=>getComputedStyle(e).getPropertyValue('--accent').trim());
 await follow(page,'Mude a cor de destaque para #112233');
 await expect.poll(()=>preview(page).locator('html').evaluate(e=>getComputedStyle(e).getPropertyValue('--accent').trim())).toBe('#112233');
 await page.reload();
 await page.locator('.history-title').filter({hasText:'Crie um site para uma hamburgueria'}).click();
 await page.getByRole('button',{name:'Versões',exact:true}).click();
 await expect(page.locator('.revision-list')).toContainText('Antes de: Mude a cor');
 await expect(page.frameLocator('iframe[title="Prévia da versão anterior"]').locator('h1')).toBeVisible();
 page.once('dialog',d=>d.accept());
 await page.getByRole('button',{name:'Restaurar versão'}).click();
 await expect.poll(()=>preview(page).locator('html').evaluate(e=>getComputedStyle(e).getPropertyValue('--accent').trim())).toBe(color);
});
