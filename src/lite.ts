import {renderPlan,type Profile} from './design-dna';
import type {Message,Reply} from './assistant';
const esc=(s:string)=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
export function liteReply(messages:Message[],html?:string,conversationOnly=false):Reply{
 const user=messages.filter(m=>m.role==='user').map(m=>m.content.trim()),last=user.at(-1)||'',all=user.join(' ');
 if(/^(oi|ol[aá]|eae|opa|bom dia|boa tarde|boa noite)[!.\s]*$/i.test(last))return {action:'chat',text:'Olá! Podemos conversar, explorar ideias ou planejar um site. Como posso ajudar? Estou no modo Lite offline, com respostas limitadas.'};
 if(conversationOnly||!/site|p[aá]gina|loja|portf[oó]lio|landing|card[aá]pio|marca|empresa|html|css|design|layout|anima|projeto/i.test(all)){
 const topics:[RegExp,string][]=[
 [/como voc[eê] funciona|quem [eé] voc[eê]|o que [eé] formia/i,'Sou o Formia. Neste modo offline, uso regras e componentes locais. Para conversa aberta e raciocínio generativo, selecione um modelo Ollama ou uma API.'],
 [/o que [eé] html|para que serve html/i,'HTML estrutura o conteúdo de uma página: títulos, textos, imagens, links e formulários. CSS controla a aparência; JavaScript acrescenta interações.'],
 [/o que [eé] css|para que serve css/i,'CSS define o estilo visual de uma página, incluindo cores, fontes, alinhamentos, responsividade e animações.'],
 [/obrigad|valeu/i,'De nada!'],
 [/anima/i,'Animações leves podem usar transform e opacity em CSS. Para movimento cinematográfico, uma sequência de frames extraída de um vídeo pode ser controlada pela rolagem.'],
 [/ideia|brainstorm|sugest/i,'Podemos começar pelo problema que você quer resolver, pelo público e pelo resultado esperado. Qual desses pontos você já definiu?'],
 [/design|layout|visual/i,'Um bom layout começa pela hierarquia: uma mensagem principal, tipografia legível, espaçamento consistente e contraste. Evite decoração sem função.']
 ];
 const known=topics.find(([pattern])=>pattern.test(last));return {action:'chat',text:known?known[1]:'Posso ajudar com planejamento e conceitos básicos no modo Lite. Para responder a essa pergunta de forma aberta, selecione uma IA generativa no menu de modelos. Ollama é local e não cobra por mensagem; OpenRouter oferece modelos gratuitos sujeitos a limites.'};
 }
 if(/refer[eê]ncia|inspira[cç][aã]o/.test(last.toLowerCase())&&!/\b(crie|gere|fa[cç]a)\b/i.test(last))return {action:'references',text:'Posso consultar referências visuais abertas, se você permitir a busca externa.',query:last.slice(0,100)};
 const build=/\b(crie|criar|gere|gerar|fa[cç]a|construa|desenvolva|implemente|pode come[cç]ar|pode fazer)\b/i.test(last)&&!/\b(como|seria|podemos|discutir|pensando)\b/i.test(last);
 if(html&&/\b(altere|mude|melhore|troque|adicione)\b/i.test(last)){
 const d=new DOMParser().parseFromString(html,'text/html');
 const color=last.match(/#[0-9a-f]{6}\b/i)?.[0];
 if(color){d.documentElement.style.setProperty('--accent',color);return {action:'build',text:'Cor de destaque atualizada pelo editor local.',html:'<!doctype html>'+d.documentElement.outerHTML}}
 if(/anima/i.test(last)){const style=d.createElement('style');style.textContent='@keyframes formiaReveal{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}main{animation:formiaReveal .65s ease both}@media(prefers-reduced-motion:reduce){main{animation:none}}';d.head.append(style);return {action:'build',text:'Adicionei uma entrada suave e leve ao conteúdo.',html:'<!doctype html>'+d.documentElement.outerHTML}}
 return {action:'chat',text:'O modo Lite consegue trocar cores HEX e adicionar animações simples. Para alterações mais específicas, use o editor visual ou selecione um modelo de IA nas configurações.'}
 }
 if(!build)return {action:'chat',text:user.length<3?'Qual é o objetivo do site e o nome da marca? Você prefere um estilo editorial, minimalista ou mais cinematográfico?':'Já podemos montar uma primeira versão. Diga “crie o site” quando quiser gerar o layout. O modo Lite usa layouts locais; não é um modelo de linguagem generativo.'};
 if(!/site|p[aá]gina|loja|portf[oó]lio|landing|card[aá]pio|marca|empresa/i.test(all))return {action:'chat',text:'Qual tipo de site você quer criar? Informe o nome e o segmento.'};
 const type=/hamb[uú]rg|restaurante|boteco|card[aá]pio|caf[eé]/i.test(all)?'food':/portf[oó]lio|fotogr|ag[eê]ncia/i.test(all)?'portfolio':/loja|produto|ecommerce/i.test(all)?'product':'business';
 const named=all.match(/(?:nome(?: da marca| do site)?[ :]+|chamad[oa] |marca[ :]+)["“]?([^\n,.;"”]{2,50})/i)?.[1]?.trim();
 const title=esc(named||({food:'Casa & Sabor',portfolio:'Estúdio',product:'Coleção',business:'Seu negócio'}[type]));
 const dark=/escuro|dark|preto|cinematogr/i.test(all)||type==='product';
 const accent=type==='food'?'#ae4828':type==='portfolio'?'#6f7665':type==='product'?'#c3a982':'#285b52';
 const intro={food:'Uma experiência para compartilhar.',portfolio:'Ideias que ganham forma.',product:'Design que faz a diferença.',business:'Uma nova maneira de fazer acontecer.'}[type];
 const sections={food:['Cardápio','Nossa história','Visite-nos'],portfolio:['Projetos','Processo','Contato'],product:['Coleção','Detalhes','Contato'],business:['Serviços','Sobre nós','Contato']}[type];
 const profile:Profile=type==='food'?'restaurant':type==='product'?'product':type==='portfolio'?'portfolio':/curso|escola|educa/i.test(all)?'education':/software|saas|plataforma/i.test(all)?'software':'business';
 const page=renderPlan({profile,brand:named||({food:'Sua marca',portfolio:'Estúdio',product:'Coleção',business:'Seu negócio'}[type]),headline:intro,description:'Apresente aqui a proposta real da sua marca.',cta:sections[0],sections:sections.map(title=>({title,description:'Edite esta seção com as informações do projeto.'})),tone:dark?'dark':'light',accent});
 return {action:'build',text:'Criei uma base responsiva no modo Lite, com animação de entrada. As áreas de conteúdo e imagem são editáveis; não inventei preços ou informações da marca.',html:page};
}
