#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use serde_json::{json,Value};
mod native_ai;
use tauri::Manager;
use tauri::Emitter;
use std::sync::atomic::{AtomicBool,Ordering};
static SETUP_RUNNING:AtomicBool=AtomicBool::new(false);
static SETUP_CANCEL:AtomicBool=AtomicBool::new(false);
#[tauri::command]
async fn ask_ai(provider:String, model:String, key:String, messages:Vec<Value>,max_tokens:Option<u32>,json_mode:Option<bool>) -> Result<String,String>{
 if model.trim().is_empty() || messages.len()>24 || messages.iter().map(|v|v.to_string().len()).sum::<usize>()>350000 {return Err("Contexto ou modelo inválido.".into());}
 let limit=max_tokens.unwrap_or(2200).clamp(128,4096);
 let url=match provider.as_str(){"openai"=>"https://api.openai.com/v1/chat/completions","ollama"=>"http://127.0.0.1:11434/api/chat","openrouter"=>"https://openrouter.ai/api/v1/chat/completions","anthropic"=>"https://api.anthropic.com/v1/messages","deepseek"=>"https://api.deepseek.com/chat/completions","groq"=>"https://api.groq.com/openai/v1/chat/completions",_=>return Err("Provedor inválido.".into())};
 if provider!="ollama" && key.trim().is_empty(){return Err("Adicione a chave do provedor em Configurações ou selecione Formia Lite (sem chave).".into());}
 if provider=="openrouter" && model!="openrouter/free" && !model.ends_with(":free"){return Err("O modo OpenRouter gratuito aceita somente modelos :free ou openrouter/free.".into());}
 let client=reqwest::Client::builder().connect_timeout(std::time::Duration::from_secs(8)).timeout(std::time::Duration::from_secs(240)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha ao iniciar conexão.")?;
 let mut request=if provider=="anthropic"{
 let system=messages.iter().filter(|m|m["role"]=="system").filter_map(|m|m["content"].as_str()).collect::<Vec<_>>().join("\n");
 let history:Vec<Value>=messages.into_iter().filter(|m|m["role"]!="system").collect();
 client.post(url).header("x-api-key",&key).header("anthropic-version","2023-06-01").json(&json!({"model":model,"system":system,"messages":history,"max_tokens":limit}))
 }else if provider=="ollama"{
 let mut payload=json!({"model":model,"messages":messages,"stream":false,"keep_alive":"2m","options":{"num_ctx":6144,"num_predict":limit,"temperature":0.3}});
 if json_mode.unwrap_or(false){payload["format"]=json!("json");}
 client.post(url).json(&payload)
 }else{
 let mut payload=json!({"model":model,"messages":messages,"stream":false,"max_tokens":limit});
 if provider=="openrouter"{payload["provider"]=json!({"allow_fallbacks":true,"max_price":{"prompt":0,"completion":0}});}
 client.post(url).json(&payload)
 };
 if provider!="ollama"&&provider!="anthropic"{request=request.bearer_auth(key);}
 let response=request.send().await.map_err(|e|if e.is_timeout(){"O modelo demorou demais. Tente um modelo menor ou Formia Lite.".to_owned()}else if provider=="ollama"{"Ollama não está em execução. Use Formia Lite sem configuração ou inicie o Ollama.".to_owned()}else{"Não foi possível acessar a API selecionada. Confira sua conexão.".to_owned()})?;
 let status=response.status().as_u16();
 if status==429 && provider=="openrouter"{let retry=response.headers().get("retry-after").and_then(|v|v.to_str().ok()).unwrap_or("").to_string();let v:Value=response.json().await.unwrap_or(json!({}));let msg=v["error"]["message"].as_str().unwrap_or("").to_lowercase();let upstream=v["error"]["metadata"]["provider_name"].is_string()||msg.contains("upstream")||msg.contains("provider");let source=v["error"]["metadata"]["limit_source"].as_str().unwrap_or("");let daily=source.contains("daily")||source.contains("free_model")&&source.contains("day")||msg.contains("per-day")||msg.contains("daily")||msg.contains("per day");return Err(if daily{"OPENROUTER_DAILY: Cota diária da conta atingida.".into()}else if upstream{"OPENROUTER_BUSY: Modelo gratuito temporariamente ocupado; isso não significa que seus créditos acabaram.".into()}else{format!("OPENROUTER_RATE: Limite temporário de requisições. {}",if retry.is_empty(){"Tente novamente depois.".to_owned()}else{format!("Retry-After: {}.",retry.chars().take(60).collect::<String>())})});}
 if !(200..300).contains(&status){return Err(match status{401|403=>"Chave inválida ou acesso não autorizado.".into(),402=>"Saldo ou plano insuficiente no provedor.".into(),429=>"Limite de utilização do provedor atingido. Use Lite sem cobrança ou tente mais tarde.".into(),404=>"Modelo não encontrado. Selecione outro modelo.".into(),_=>format!("Provedor retornou HTTP {}.",status)});}
 let body:Value=response.json().await.map_err(|_|"Resposta inválida do provedor.")?;
 if body["error"]["code"]==429{return Err("OPENROUTER_BUSY: O modelo respondeu com limite temporário.".into());}
 if provider=="anthropic"{return body["content"].as_array().map(|a|a.iter().filter_map(|v|v["text"].as_str()).collect::<Vec<_>>().join("\n")).filter(|s|!s.is_empty()).ok_or_else(||"Resposta sem texto.".into());}
 if provider=="ollama"{return body["message"]["content"].as_str().map(str::to_owned).ok_or_else(||"Resposta local sem texto.".into());}
 body["choices"][0]["message"]["content"].as_str().map(str::to_owned).ok_or_else(||"Resposta sem texto.".into())
}
#[tauri::command]
async fn ollama_models()->Result<Vec<String>,String>{
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(3)).build().map_err(|_|"Falha ao iniciar conexão.")?;
 let body:Value=client.get("http://127.0.0.1:11434/api/tags").send().await.map_err(|_|"Ollama não encontrado.")?.error_for_status().map_err(|_|"Ollama indisponível.")?.json().await.map_err(|_|"Resposta inválida.")?;
 Ok(body["models"].as_array().map(|a|a.iter().filter_map(|m|m["name"].as_str().map(str::to_owned)).collect()).unwrap_or_default())
}
#[tauri::command]
async fn search_references(query:String)->Result<Vec<Value>,String>{
 if query.trim().is_empty()||query.len()>480{return Err("Busca inválida.".into());}
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(20)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let result:Value=client.get("https://api.openverse.org/v1/images/").query(&[("q",query.as_str()),("page_size","6")]).send().await.map_err(|_|"Busca indisponível.")?.error_for_status().map_err(|_|"Openverse indisponível.")?.json().await.map_err(|_|"Resposta inválida.")?;
 Ok(result["results"].as_array().map(|items|items.iter().filter_map(|v|{
 let url=v["foreign_landing_url"].as_str()?;let thumb=v["thumbnail"].as_str()?;
 if !url.starts_with("https://")||!thumb.starts_with("https://api.openverse.org/"){return None;}
 Some(json!({"title":format!("{} · {}",v["title"].as_str().unwrap_or("Imagem"),v["license"].as_str().unwrap_or("ver licença")),"url":url,"thumbnail":thumb}))
 }).collect()).unwrap_or_default())
}
#[tauri::command]
fn open_reference(url:String)->Result<(),String>{
 let parsed=reqwest::Url::parse(&url).map_err(|_|"URL inválida.")?;
 if parsed.scheme()!="https"||parsed.host_str().is_none()||!parsed.username().is_empty()||parsed.password().is_some(){return Err("Somente links HTTPS públicos.".into());}
 #[cfg(target_os="windows")]
 {std::process::Command::new("rundll32.exe").arg("url.dll,FileProtocolHandler").arg(parsed.as_str()).spawn().map_err(|_|"Não foi possível abrir o navegador.")?;Ok(())}
 #[cfg(not(target_os="windows"))]
 {Err("Abertura externa ainda disponível apenas no Windows.".into())}
}
#[tauri::command]
async fn transcribe_audio(key:String,bytes:Vec<u8>,mime:Option<String>)->Result<String,String>{
 if key.trim().is_empty()||bytes.is_empty()||bytes.len()>20*1024*1024{return Err("Chave ou áudio inválido.".into());}
 let ext=match mime.as_deref().unwrap_or("audio/webm").split(';').next().unwrap_or(""){"audio/mpeg"=>"mp3","audio/wav"|"audio/x-wav"=>"wav","audio/mp4"|"audio/x-m4a"=>"m4a","audio/ogg"=>"ogg",_=>"webm"};
 let part=reqwest::multipart::Part::bytes(bytes).file_name(format!("audio.{}",ext));
 let form=reqwest::multipart::Form::new().text("model","whisper-1").text("language","pt").part("file",part);
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(120)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let response=client.post("https://api.openai.com/v1/audio/transcriptions").bearer_auth(key).multipart(form).send().await.map_err(|_|"Falha ao transcrever.")?;
 if !response.status().is_success(){return Err(format!("Transcrição: HTTP {}",response.status().as_u16()));}
 let body:Value=response.json().await.map_err(|_|"Resposta inválida.")?;
 body["text"].as_str().map(str::to_owned).ok_or_else(||"Sem transcrição.".into())
}
#[tauri::command]
async fn generate_image(key:String,prompt:String)->Result<String,String>{
 if key.trim().is_empty()||prompt.trim().is_empty()||prompt.len()>12000{return Err("Chave ou descrição inválida.".into());}
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(240)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let response=client.post("https://api.openai.com/v1/images/generations").bearer_auth(key).json(&json!({"model":"gpt-image-1","prompt":prompt,"size":"1024x1024","quality":"low"})).send().await.map_err(|_|"Falha na geração.")?;
 if !response.status().is_success(){return Err(format!("Imagem: HTTP {}",response.status().as_u16()));}
 let body:Value=response.json().await.map_err(|_|"Resposta inválida.")?;
 body["data"][0]["b64_json"].as_str().map(|s|format!("data:image/png;base64,{}",s)).ok_or_else(||"Imagem ausente.".into())
}
#[tauri::command]
async fn neural_voice(key:String,text:String)->Result<Vec<u8>,String>{
 if key.trim().is_empty()||text.is_empty()||text.len()>12000{return Err("Chave ou texto inválido.".into());}
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(90)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let response=client.post("https://api.openai.com/v1/audio/speech").bearer_auth(key).json(&json!({"model":"gpt-4o-mini-tts","voice":"coral","input":text,"response_format":"mp3"})).send().await.map_err(|_|"Falha na síntese.")?;
 if !response.status().is_success(){return Err(format!("Voz: HTTP {}",response.status().as_u16()));}
 Ok(response.bytes().await.map_err(|_|"Áudio inválido.")?.to_vec())
}
#[tauri::command]
async fn publish_site(token:String,site_id:String,html:String)->Result<String,String>{
 if token.trim().is_empty()||site_id.is_empty()||!site_id.chars().all(|c|c.is_ascii_alphanumeric()||c=='-')||html.len()>4000000{return Err("Configuração de publicação inválida.".into());}
 use sha1::{Sha1,Digest};
 let hash=format!("{:x}",Sha1::digest(html.as_bytes()));
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(60)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let base="https://api.netlify.com/api/v1";
 let response=client.post(format!("{}/sites/{}/deploys",base,site_id)).bearer_auth(&token).json(&json!({"files":{"/index.html":hash}})).send().await.map_err(|_|"Falha ao criar deploy.")?;
 if !response.status().is_success(){return Err(format!("Netlify: HTTP {}",response.status().as_u16()));}
 let deploy:Value=response.json().await.map_err(|_|"Deploy inválido.")?;
 let id=deploy["id"].as_str().filter(|s|s.chars().all(|c|c.is_ascii_alphanumeric()||c=='-')).ok_or("ID inválido.")?;
 if deploy["required"].as_array().map(|a|a.iter().any(|v|v.as_str()==Some(hash.as_str()))).unwrap_or(false){
 let response=client.put(format!("{}/deploys/{}/files/index.html",base,id)).bearer_auth(&token).header("Content-Type","application/octet-stream").body(html).send().await.map_err(|_|"Falha no upload.")?;
 if !response.status().is_success(){return Err(format!("Upload: HTTP {}",response.status().as_u16()));}}
 Ok(format!("Deploy enviado: {}. Verifique o estado no painel Netlify.",id))
}
#[tauri::command]
async fn video_start(token:String, prompt:String, image:Option<String>)->Result<Value,String>{
 if token.trim().is_empty()||prompt.trim().is_empty()||prompt.len()>12000{return Err("Configure Replicate e informe a descrição.".into());}
 let mut input=json!({"prompt":prompt});
 if let Some(i)=image {if !i.starts_with("data:image/")||i.len()>6000000{return Err("Imagem inválida ou grande demais.".into());}input["image"]=json!(i);}
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(45)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let response=client.post("https://api.replicate.com/v1/predictions").bearer_auth(token).json(&json!({"version":"c441c271f0cfd578aa0cd14a8488329dd10b796313a9335573a4a63507a976a5","input":input})).send().await.map_err(|_|"Falha ao iniciar vídeo.")?;
 if !response.status().is_success(){return Err(format!("Replicate: HTTP {}",response.status().as_u16()));}
 response.json().await.map_err(|_|"Resposta inválida.".into())
}
#[tauri::command]
async fn video_status(token:String,id:String)->Result<Value,String>{
 if token.trim().is_empty()||id.is_empty()||id.len()>100||!id.chars().all(|c|c.is_ascii_alphanumeric()||c=='-'){return Err("Identificador inválido.".into());}
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(30)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let response=client.get(format!("https://api.replicate.com/v1/predictions/{}",id)).bearer_auth(token).send().await.map_err(|_|"Falha ao consultar vídeo.")?;
 if !response.status().is_success(){return Err(format!("Replicate: HTTP {}",response.status().as_u16()));}
 response.json().await.map_err(|_|"Resposta inválida.".into())
}
#[tauri::command]
async fn chrome_audit(html:String)->Result<Vec<String>,String>{
 if html.is_empty()||html.len()>4000000{return Err("HTML inválido.".into());}
 tauri::async_runtime::spawn_blocking(move || {
 #[cfg(target_os="windows")]
 {
 let candidates=["PROGRAMFILES","PROGRAMFILES(X86)","LOCALAPPDATA"];
 let chrome=candidates.iter().filter_map(|k|std::env::var_os(k)).map(|p|std::path::PathBuf::from(p).join("Google/Chrome/Application/chrome.exe")).find(|p|p.is_file()).ok_or("Google Chrome não encontrado.")?;
 let temp=tempfile::tempdir().map_err(|_|"Falha ao criar perfil temporário.")?;
 let file=temp.path().join("index.html");
 let safe=format!("<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; img-src data:; form-action 'none'; base-uri 'none'\"><iframe sandbox=\"\" style=\"width:100%;height:95vh;border:0\" srcdoc=\"{}\"></iframe>",html.replace('&',"&amp;").replace('"',"&quot;").replace('<',"&lt;").replace('>',"&gt;"));
 std::fs::write(&file,safe).map_err(|_|"Falha ao preparar HTML.")?;
 let url=reqwest::Url::from_file_path(&file).map_err(|_|"Caminho inválido.")?;
 let mut child=std::process::Command::new(chrome).arg("--headless").arg("--disable-background-networking").arg("--no-first-run").arg("--no-default-browser-check").arg(format!("--user-data-dir={}",temp.path().join("profile").display())).arg("--dump-dom").arg(url.as_str()).stdout(std::process::Stdio::null()).stderr(std::process::Stdio::null()).spawn().map_err(|_|"Falha ao abrir Chrome.")?;
 let start=std::time::Instant::now();
 loop {if let Some(status)=child.try_wait().map_err(|_|"Falha ao consultar Chrome.")?{return if status.success(){Ok(vec!["Chrome iniciou e carregou a prévia isolada.".into(),"Teste de carregamento; não é auditoria visual completa.".into()])}else{Err("Chrome retornou erro.".into())};}if start.elapsed().as_secs()>30{let _=child.kill();let _=child.wait();return Err("Chrome excedeu o limite de tempo.".into());}std::thread::sleep(std::time::Duration::from_millis(250));}
 }
 #[cfg(not(target_os="windows"))]
 {Err("Teste Chrome disponível no Windows.".into())}
 }).await.map_err(|_|"Falha na tarefa Chrome.")?
}
#[tauri::command]
async fn local_media(task:String,bytes:Vec<u8>)->Result<String,String>{
 let path=match task.as_str(){"transcribe"=>"transcribe","background"=>"remove-background",_=>return Err("Tarefa inválida.".into())};
 if bytes.is_empty()||bytes.len()>20*1024*1024{return Err("Arquivo inválido.".into());}
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(600)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let form=reqwest::multipart::Form::new().part("file",reqwest::multipart::Part::bytes(bytes).file_name("input"));
 let response=client.post(format!("http://127.0.0.1:7869/{}",path)).multipart(form).send().await.map_err(|_|"Inicie o serviço local em local-tools/server.py.")?;
 if !response.status().is_success(){return Err(format!("Serviço local: HTTP {}",response.status().as_u16()));}
 if task=="transcribe"{let v:Value=response.json().await.map_err(|_|"Resposta inválida.")?;return v["text"].as_str().map(str::to_owned).ok_or_else(||"Transcrição ausente.".into());}
 use base64::Engine;
 let bytes=response.bytes().await.map_err(|_|"Imagem inválida.")?;
 Ok(format!("data:image/png;base64,{}",base64::engine::general_purpose::STANDARD.encode(bytes)))
}
#[tauri::command]
async fn advanced_local(task:String,text:Option<String>,bytes:Option<Vec<u8>>)->Result<Value,String>{
 let (path,field,mime)=match task.as_str(){
 "health"=>("health","","application/json"),"voice"=>("voice","text","audio/wav"),"image"=>("image","prompt","image/png"),"video"=>("video","prompt","video/mp4"),"mesh"=>("mesh","file","model/obj"),"frames"=>("frames","file","application/zip"),"interpolate"=>("interpolate","file","video/mp4"),"audit"=>("audit","html","application/json"),"lighthouse"=>("lighthouse","html","application/json"),_=>return Err("Tarefa inválida.".into())};
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(900)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let url=format!("http://127.0.0.1:7869/advanced/{}",path);
 let response=if task=="health"{client.get(url).send().await}else{
 let form=if field=="file"{let data=bytes.ok_or("Arquivo ausente.")?;if data.is_empty()||data.len()>50*1024*1024{return Err("Arquivo inválido ou grande demais.".into());}reqwest::multipart::Form::new().part("file",reqwest::multipart::Part::bytes(data).file_name("input"))}else{let data=text.ok_or("Texto ausente.")?;if data.is_empty()||data.len()>4000000{return Err("Texto inválido.".into());}reqwest::multipart::Form::new().text(field,data)};
 client.post(url).multipart(form).send().await
 }.map_err(|_|"Inicie o servidor local em local-tools/server.py.")?;
 if !response.status().is_success(){let status=response.status().as_u16();let error=response.text().await.unwrap_or_default();return Err(format!("Motor local HTTP {}: {}",status,error.chars().take(1500).collect::<String>()));}
 if mime=="application/json"{return response.json().await.map_err(|_|"Resposta inválida.".into());}
 use base64::Engine;
 let data=response.bytes().await.map_err(|_|"Mídia inválida.")?;
 if data.len()>80*1024*1024{return Err("Resultado acima de 80 MB.".into());}
 Ok(json!({"data":format!("data:{};base64,{}",mime,base64::engine::general_purpose::STANDARD.encode(data))}))
}
#[tauri::command]
async fn setup_local_ai(app:tauri::AppHandle,model:String)->Result<String,String>{
 if !["qwen2.5:0.5b","qwen2.5:1.5b","qwen2.5:3b","qwen2.5:7b"].contains(&model.as_str()){return Err("Modelo local não reconhecido.".into());}
 if SETUP_RUNNING.swap(true,Ordering::SeqCst){return Err("Já existe uma instalação em andamento.".into());}
 struct Guard;impl Drop for Guard{fn drop(&mut self){SETUP_RUNNING.store(false,Ordering::SeqCst);}}
 let _guard=Guard;SETUP_CANCEL.store(false,Ordering::SeqCst);
 let progress=|stage:&str,message:&str|{let _=app.emit("local-setup-progress",json!({"stage":stage,"message":message}));};
 progress("checking","Verificando instalação e serviço local.");
 #[cfg(target_os="windows")]
 {
 let client=reqwest::Client::builder().connect_timeout(std::time::Duration::from_secs(4)).timeout(std::time::Duration::from_secs(900)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let ping=reqwest::Client::builder().timeout(std::time::Duration::from_secs(3)).build().map_err(|_|"Falha de conexão.")?;
 if ping.get("http://127.0.0.1:11434/api/tags").send().await.map(|r|r.status().is_success()).unwrap_or(false)==false{
 let app_install=app.clone();
 tauri::async_runtime::spawn_blocking(move ||->Result<(),String>{
 use std::os::windows::process::CommandExt;
 let candidate=std::env::var_os("LOCALAPPDATA").map(|p|std::path::PathBuf::from(p).join("Programs/Ollama/ollama.exe"));
 if !candidate.as_ref().map(|p|p.is_file()).unwrap_or(false){
 let _=app_install.emit("local-setup-progress",json!({"stage":"installing","message":"Instalando Ollama pelo WinGet. O instalador não informa porcentagem."}));
 let mut child=std::process::Command::new("winget.exe").args(["install","--id","Ollama.Ollama","--exact","--source","winget","--silent","--accept-package-agreements","--accept-source-agreements","--disable-interactivity"]).creation_flags(0x08000000).spawn().map_err(|_|"WinGet não está disponível neste Windows. Use o modo Lite ou instale Ollama pelo site oficial.")?;
 let start=std::time::Instant::now();loop{if SETUP_CANCEL.load(Ordering::SeqCst){let _=child.kill();let _=child.wait();return Err("Instalação interrompida. O instalador do sistema pode ainda estar concluindo.".into());}let _=app_install.emit("local-setup-progress",json!({"stage":"installing","message":"Aguardando instalador do Windows","elapsed":start.elapsed().as_secs()}));if let Some(st)=child.try_wait().map_err(|_|"Falha ao instalar Ollama.")?{if !st.success()&&!candidate.as_ref().map(|p|p.is_file()).unwrap_or(false){return Err("WinGet não concluiu a instalação. Verifique permissões e espaço livre.".into());}break;}if start.elapsed().as_secs()>600{let _=child.kill();let _=child.wait();return Err("Instalação excedeu o limite de tempo.".into());}std::thread::sleep(std::time::Duration::from_millis(500));}
 }
 let exe=candidate.filter(|p|p.is_file()).unwrap_or_else(||std::path::PathBuf::from("ollama.exe"));
 let _=std::process::Command::new(exe).arg("serve").env("OLLAMA_HOST","127.0.0.1:11434").creation_flags(0x08000000).stdout(std::process::Stdio::null()).stderr(std::process::Stdio::null()).spawn();
 Ok(())
 }).await.map_err(|_|"Falha na instalação.")??;
 }
 progress("starting","Aguardando o serviço Ollama iniciar.");
 let ready=tauri::async_runtime::spawn_blocking(||{let start=std::time::Instant::now();while start.elapsed().as_secs()<45{if SETUP_CANCEL.load(Ordering::SeqCst){return false;}if std::net::TcpStream::connect_timeout(&"127.0.0.1:11434".parse().unwrap(),std::time::Duration::from_secs(1)).is_ok(){return true;}std::thread::sleep(std::time::Duration::from_millis(500));}false}).await.map_err(|_|"Falha na inicialização.")?;
 if !ready{return Err("Ollama foi instalado, mas não iniciou. Reabra o aplicativo ou tente de novo.".into());}
 if SETUP_CANCEL.load(Ordering::SeqCst){return Err("Instalação cancelada.".into());}
 progress("download","Conectando ao catálogo de modelos.");
 let mut response=client.post("http://127.0.0.1:11434/api/pull").json(&json!({"model":model,"stream":true})).send().await.map_err(|_|"Não foi possível iniciar o download do modelo.")?;
 if !response.status().is_success(){return Err(format!("Download do modelo: HTTP {}",response.status().as_u16()));}
 let mut buffer=Vec::<u8>::new();let mut layers=std::collections::HashMap::<String,(u64,u64)>::new();let mut success=false;let started=std::time::Instant::now();
 loop{
 if SETUP_CANCEL.load(Ordering::SeqCst){return Err("Download cancelado. Você pode retomá-lo depois.".into());}
 let chunk=response.chunk().await.map_err(|_|"Conexão interrompida durante o download. Tente retomar.")?;
 let Some(chunk)=chunk else{break};buffer.extend_from_slice(&chunk);
 if buffer.len()>1_000_000{return Err("Resposta de progresso inválida.".into());}
 while let Some(pos)=buffer.iter().position(|b|*b==b'\n'){
 let line:Vec<u8>=buffer.drain(..=pos).collect();let Ok(v)=serde_json::from_slice::<Value>(&line) else{continue};
 if v["error"].is_string(){return Err("Ollama informou falha no download. Verifique espaço em disco e rede.".into());}
 let status=v["status"].as_str().unwrap_or("download");
 if let (Some(d),Some(t))=(v["digest"].as_str(),v["total"].as_u64()){layers.insert(d.to_owned(),(v["completed"].as_u64().unwrap_or(0).min(t),t));}
 let completed:u64=layers.values().map(|v|v.0).sum();let total:u64=layers.values().map(|v|v.1).sum();
 let _=app.emit("local-setup-progress",json!({"stage":"download","message":status,"completed":completed,"total":total,"elapsed":started.elapsed().as_secs()}));
 if status=="success"{success=true;break;}
 }
 if success{break;}
 }
 if !success{if let Ok(v)=serde_json::from_slice::<Value>(&buffer){success=v["status"]=="success";}}
 if !success{return Err("O download terminou sem confirmação de sucesso.".into());}
 progress("ready","Modelo instalado e pronto para usar.");
 return Ok(model);
 }
 #[cfg(not(target_os="windows"))]
 {Err("Instalação guiada disponível nesta versão apenas no Windows.".into())}
}
#[tauri::command]
fn cancel_local_setup(){SETUP_CANCEL.store(true,Ordering::SeqCst);}
#[tauri::command]
fn hardware_profile()->Value{let mut sys=sysinfo::System::new();sys.refresh_memory();sys.refresh_cpu_all();let ram=sys.total_memory();let available=sys.available_memory();let cpu=sys.cpus().first().map(|c|c.brand()).unwrap_or("CPU não identificada");let model=if ram<6*1024*1024*1024{"qwen2.5:0.5b"}else if ram<12*1024*1024*1024{"qwen2.5:1.5b"}else if ram<24*1024*1024*1024{"qwen2.5:3b"}else{"qwen2.5:7b"};json!({"ram":ram,"available":available,"cpu":cpu,"threads":sys.cpus().len(),"model":model})}
#[tauri::command]
async fn free_models(key:String)->Result<Vec<Value>,String>{let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(15)).build().map_err(|_|"Falha de conexão.")?;let r=client.get("https://openrouter.ai/api/v1/models").send().await.map_err(|_|"Catálogo indisponível.")?.error_for_status().map_err(|_|"Catálogo indisponível.")?;let body:Value=r.json().await.map_err(|_|"Catálogo inválido.")?;let _=key;Ok(body["data"].as_array().map(|a|a.iter().filter(|m|m["id"].as_str().map(|id|id.ends_with(":free")).unwrap_or(false)).filter_map(|m|Some(json!({"id":m["id"].as_str()?,"name":m["name"].as_str().unwrap_or("Modelo gratuito"),"context":m["context_length"]}))).take(60).collect()).unwrap_or_default())}
#[tauri::command]
async fn publish_chat(token:String,site_id:String,html:String)->Result<String,String>{
 if token.is_empty()||site_id.len()>100||!site_id.chars().all(|c|c.is_ascii_alphanumeric()||c=='-')||html.len()>4_000_000{return Err("Configuração de compartilhamento inválida.".into());}
 use sha1::{Sha1,Digest};
 let hash=format!("{:x}",Sha1::digest(html.as_bytes()));
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(45)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let res=client.post(format!("https://api.netlify.com/api/v1/sites/{}/deploys",site_id)).bearer_auth(&token).json(&json!({"files":{"/index.html":hash}})).send().await.map_err(|_|"Falha ao publicar conversa.")?.error_for_status().map_err(|_|"Netlify recusou a publicação.")?;
 let deploy:Value=res.json().await.map_err(|_|"Deploy inválido.")?;let id=deploy["id"].as_str().filter(|s|s.chars().all(|c|c.is_ascii_alphanumeric()||c=='-')).ok_or("ID de deploy inválido.")?;
 if deploy["required"].as_array().map(|a|a.iter().any(|x|x.as_str()==Some(hash.as_str()))).unwrap_or(false){client.put(format!("https://api.netlify.com/api/v1/deploys/{}/files/index.html",id)).bearer_auth(&token).header("Content-Type","application/octet-stream").body(html).send().await.map_err(|_|"Falha no envio.")?.error_for_status().map_err(|_|"Envio recusado.")?;}
 for _ in 0..15{let v:Value=client.get(format!("https://api.netlify.com/api/v1/deploys/{}",id)).bearer_auth(&token).send().await.map_err(|_|"Falha ao verificar publicação.")?.error_for_status().map_err(|_|"Verificação recusada.")?.json().await.map_err(|_|"Estado inválido.")?;if v["state"]=="ready"{return v["deploy_ssl_url"].as_str().filter(|u|u.starts_with("https://")).map(str::to_owned).ok_or_else(||"Publicação sem URL HTTPS.".into());}if v["state"]=="error"{return Err("A publicação falhou no Netlify.".into());}tauri::async_runtime::spawn_blocking(||std::thread::sleep(std::time::Duration::from_secs(2))).await.map_err(|_|"Falha ao aguardar publicação.")?;}
 Err("A publicação ainda não foi confirmada. Confira o painel do Netlify.".into())
}
#[tauri::command]
async fn free_quota(key:String)->Result<Value,String>{
 if key.trim().is_empty(){return Err("Insira a chave OpenRouter.".into());}
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(12)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let response=client.get("https://openrouter.ai/api/v1/key").bearer_auth(key.trim()).send().await.map_err(|_|"Não foi possível consultar a chave.")?;
 if !response.status().is_success(){return Err(format!("Consulta da chave: HTTP {}",response.status().as_u16()));}
 let v:Value=response.json().await.map_err(|_|"Resposta inválida.")?;
 Ok(json!({"daily":v["data"]["free_model_daily_requests"],"freeTier":v["data"]["is_free_tier"],"usage":v["data"]["usage_daily"]}))
}
fn main(){tauri::Builder::default().manage(native_ai::EngineState::default()).invoke_handler(tauri::generate_handler![ask_ai,search_references,open_reference,transcribe_audio,generate_image,neural_voice,publish_site,video_start,video_status,chrome_audit,local_media,advanced_local,ollama_models,setup_local_ai,cancel_local_setup,hardware_profile,free_models,publish_chat,free_quota,native_ai::native_models,native_ai::setup_native_ai,native_ai::cancel_native_setup,native_ai::native_chat]).build(tauri::generate_context!()).expect("error building Formia").run(|app,event|{if matches!(event,tauri::RunEvent::Exit){app.state::<native_ai::EngineState>().stop();}});}
