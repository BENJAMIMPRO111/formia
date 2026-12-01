import {renderPlan,type Profile} from './design-dna';
import type {Message,Reply} from './assistant';
const esc=(s:string)=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
export function liteReply(messages:Message[],html?:string,conversationOnly=false):Reply{
 const user=messages.filter(m=>m.role==='user').map(m=>m.content.trim()),last=user.at(-1)||'',all=user.join(' ');
 if(/^(oi|ol[aá]|eae|opa|bom dia|boa tarde|boa noite)[!.\s]*$/i.test(last))return {action:'chat',text:'Olá! Podemos conversar. Em que posso ajudar hoje?'};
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
 const previous=messages.at(-2)?.content||'';const consent=/^(sim|pode|bora|manda|vai|ok|beleza|fa[cç]a|pode fazer)[!.\s]*$/i.test(last)&&/posso (montar|criar)|quer que eu|posso gerar/i.test(previous);const build=consent||(/\b(crie|criar|gere|gerar|fa[cç]a|construa|desenvolva|implemente|pode come[cç]ar|pode fazer)\b/i.test(last)&&!/\b(como|seria|podemos|discutir|pensando)\b/i.test(last));
 if(html&&/\b(altere|mude|melhore|troque|adicione)\b/i.test(last)){
 const d=new DOMParser().parseFromString(html,'text/html');
 const color=last.match(/#[0-9a-f]{6}\b/i)?.[0];
 if(color){d.documentElement.style.setProperty('--accent',color);return {action:'build',text:'Cor de destaque atualizada pelo editor local.',html:'<!doctype html>'+d.documentElement.outerHTML}}
 if(/anima/i.test(last)){const style=d.createElement('style');style.textContent='@keyframes formiaReveal{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}main{animation:formiaReveal .65s ease both}@media(prefers-reduced-motion:reduce){main{animation:none}}';d.head.append(style);return {action:'build',text:'Adicionei uma entrada suave e leve ao conteúdo.',html:'<!doctype html>'+d.documentElement.outerHTML}}
 return {action:'chat',text:'O modo Lite consegue trocar cores HEX e adicionar animações simples. Para alterações mais específicas, use o editor visual ou selecione um modelo de IA nas configurações.'}
 }
 if(!build){if(user.length<=2&&!/qual (é|será) o nome/i.test(previous)){const food=/hamb[uú]rg|restaurante|boteco|card[aá]pio/i.test(all);return {action:'chat',text:(food?'Podemos criar uma página com destaque para o produto, cardápio e contato.':'Vamos montar uma primeira versão com navegação clara e layout responsivo.')+' Qual é o nome da marca?'}}return {action:'chat',text:'Posso montar uma primeira versão com o que você já me contou. Quer que eu crie agora?'}}
 if(!/site|p[aá]gina|loja|portf[oó]lio|landing|card[aá]pio|marca|empresa/i.test(all))return {action:'chat',text:'Qual tipo de site você quer criar? Informe o nome e o segmento.'};
 const type=/hamb[uú]rg|restaurante|boteco|card[aá]pio|caf[eé]/i.test(all)?'food':/portf[oó]lio|fotogr|ag[eê]ncia/i.test(all)?'portfolio':/loja|produto|ecommerce/i.test(all)?'product':'business';
 const briefName=messages.findIndex((m,i)=>m.role==='assistant'&&/qual (é|será) o nome da marca/i.test(m.content)&&messages[i+1]?.role==='user');const suppliedName=briefName>=0?messages[briefName+1].content.trim().slice(0,50):undefined;
 const named=all.match(/(?:nome(?: da marca| do site)?[ :]+|chamad[oa] |marca[ :]+)["“]?([^\n,.;"”]{2,50})/i)?.[1]?.trim()||suppliedName;
 const title=esc(named||({food:'Casa & Sabor',portfolio:'Estúdio',product:'Coleção',business:'Seu negócio'}[type]));
 const dark=/escuro|dark|preto|cinematogr/i.test(all)||type==='product';
 const accent=type==='food'?'#ae4828':type==='portfolio'?'#6f7665':type==='product'?'#c3a982':'#285b52';
 const intro={food:'Uma experiência para compartilhar.',portfolio:'Ideias que ganham forma.',product:'Design que faz a diferença.',business:'Uma nova maneira de fazer acontecer.'}[type];
 const sections={food:['Cardápio','Nossa história','Visite-nos'],portfolio:['Projetos','Processo','Contato'],product:['Coleção','Detalhes','Contato'],business:['Serviços','Sobre nós','Contato']}[type];
 const profile:Profile=type==='food'?'restaurant':type==='product'?'product':type==='portfolio'?'portfolio':/curso|escola|educa/i.test(all)?'education':/software|saas|plataforma/i.test(all)?'software':'business';
 const requestedAccent=last.match(/#[0-9a-f]{6}\b/i)?.[0]||accent;
 const sectionsContent:Record<string,{title:string;description:string;items?:{title:string;description:string}[]}>={
 'Cardápio':{title:'Cardápio',description:'Explore as categorias do cardápio. As opções abaixo são uma estrutura de exemplo; adicione os itens e preços reais.',items:[{title:'Hambúrgueres',description:'Inclua nomes, ingredientes e fotografias dos lanches.'},{title:'Acompanhamentos',description:'Adicione as porções disponíveis.'},{title:'Bebidas',description:'Apresente as bebidas e seus tamanhos.'}]},
 'Nossa história':{title:'Nossa história',description:'Apresente o conceito da casa, sua identidade e a origem do negócio.'},
 'Visite-nos':{title:'Visite-nos',description:'Insira o endereço, os horários de funcionamento e o canal oficial de pedidos.'},
 'Projetos':{title:'Projetos',description:'Organize os trabalhos em uma seleção editorial. Use imagens e informações reais de cada projeto.',items:[{title:'Projeto 01',description:'Identidade, desafio e resultado.'},{title:'Projeto 02',description:'Conceito, processo e solução.'},{title:'Projeto 03',description:'Contexto, proposta e execução.'}]},
 'Processo':{title:'Processo',description:'Da primeira conversa à entrega final.',items:[{title:'Pesquisa',description:'Entender o objetivo e as necessidades.'},{title:'Conceito',description:'Definir a direção e a identidade visual.'},{title:'Entrega',description:'Refinar, validar e apresentar o resultado.'}]},
 'Coleção':{title:'Coleção',description:'Apresente o catálogo com fotografias e características reais.',items:[{title:'Produto 01',description:'Nome, material e detalhes.'},{title:'Produto 02',description:'Nome, material e detalhes.'},{title:'Produto 03',description:'Nome, material e detalhes.'}]},
 'Detalhes':{title:'Detalhes',description:'Inclua especificações, medidas, cuidados e condições reais de compra.'},
 'Serviços':{title:'Serviços',description:'Apresente os serviços que a empresa realmente oferece.',items:[{title:'Serviço 01',description:'Descreva o problema resolvido.'},{title:'Serviço 02',description:'Explique o processo e o benefício.'},{title:'Serviço 03',description:'Informe o que está incluído.'}]},
 'Sobre nós':{title:'Sobre nós',description:'Conte a história, o posicionamento e a experiência real da empresa.'},
 'Contato':{title:'Contato',description:'Adicione seu e-mail, telefone ou WhatsApp oficial.'}};
 const page=renderPlan({profile,brand:named||({food:'Sua marca',portfolio:'Estúdio',product:'Coleção',business:'Seu negócio'}[type]),headline:intro,description:type==='food'?'Conheça o cardápio e descubra os sabores da casa.':type==='portfolio'?'Explore projetos, ideias e o processo criativo.':type==='product'?'Descubra a coleção e seus detalhes.':'Conheça a proposta e os serviços da marca.',cta:sections[0],sections:sections.map(title=>sectionsContent[title]||{title,description:'Adicione as informações reais desta seção.'}),tone:dark?'dark':'light',accent:requestedAccent});
 return {action:'build',text:'Montei a primeira versão, com layout responsivo e animação de entrada. Você pode editar o conteúdo, anexar fotografias ou pedir uma alteração.',html:page};
}
