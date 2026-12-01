#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use serde_json::{json,Value};
#[tauri::command]
async fn ask_ai(provider:String, model:String, key:String, messages:Vec<Value>,max_tokens:Option<u32>,json_mode:Option<bool>) -> Result<String,String>{
 if model.trim().is_empty() || messages.len()>24 || messages.iter().map(|v|v.to_string().len()).sum::<usize>()>350000 {return Err("Contexto ou modelo inválido.".into());}
 let limit=max_tokens.unwrap_or(2200).clamp(128,4096);
 let url=match provider.as_str(){"openai"=>"https://api.openai.com/v1/chat/completions","ollama"=>"http://127.0.0.1:11434/api/chat","openrouter"=>"https://openrouter.ai/api/v1/chat/completions","anthropic"=>"https://api.anthropic.com/v1/messages","deepseek"=>"https://api.deepseek.com/chat/completions",_=>return Err("Provedor inválido.".into())};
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
 if provider=="openrouter"{payload["provider"]=json!({"allow_fallbacks":false,"max_price":{"prompt":0,"completion":0}});}
 client.post(url).json(&payload)
 };
 if provider!="ollama"&&provider!="anthropic"{request=request.bearer_auth(key);}
 let response=request.send().await.map_err(|e|if e.is_timeout(){"O modelo demorou demais. Tente um modelo menor ou Formia Lite.".to_owned()}else if provider=="ollama"{"Ollama não está em execução. Use Formia Lite sem configuração ou inicie o Ollama.".to_owned()}else{"Não foi possível acessar a API selecionada. Confira sua conexão.".to_owned()})?;
 let status=response.status().as_u16();
 if !(200..300).contains(&status){return Err(match status{401|403=>"Chave inválida ou acesso não autorizado.".into(),402=>"Saldo ou plano insuficiente no provedor.".into(),429=>"Limite de utilização do provedor atingido. Use Lite sem cobrança ou tente mais tarde.".into(),404=>"Modelo não encontrado. Selecione outro modelo.".into(),_=>format!("Provedor retornou HTTP {}.",status)});}
 let body:Value=response.json().await.map_err(|_|"Resposta inválida do provedor.")?;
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
async fn setup_local_ai()->Result<String,String>{
 #[cfg(target_os="windows")]
 {
 let client=reqwest::Client::builder().connect_timeout(std::time::Duration::from_secs(4)).timeout(std::time::Duration::from_secs(900)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha de conexão.")?;
 let ping=reqwest::Client::builder().timeout(std::time::Duration::from_secs(3)).build().map_err(|_|"Falha de conexão.")?;
 if ping.get("http://127.0.0.1:11434/api/tags").send().await.map(|r|r.status().is_success()).unwrap_or(false)==false{
 tauri::async_runtime::spawn_blocking(||->Result<(),String>{
 use std::os::windows::process::CommandExt;
 let candidate=std::env::var_os("LOCALAPPDATA").map(|p|std::path::PathBuf::from(p).join("Programs/Ollama/ollama.exe"));
 if !candidate.as_ref().map(|p|p.is_file()).unwrap_or(false){
 let mut child=std::process::Command::new("winget.exe").args(["install","--id","Ollama.Ollama","--exact","--source","winget","--silent","--accept-package-agreements","--accept-source-agreements","--disable-interactivity"]).creation_flags(0x08000000).spawn().map_err(|_|"WinGet não está disponível neste Windows. Use o modo Lite ou instale Ollama pelo site oficial.")?;
 let start=std::time::Instant::now();loop{if let Some(st)=child.try_wait().map_err(|_|"Falha ao instalar Ollama.")?{if !st.success()&&!candidate.as_ref().map(|p|p.is_file()).unwrap_or(false){return Err("WinGet não concluiu a instalação. Verifique permissões e espaço livre.".into());}break;}if start.elapsed().as_secs()>300{let _=child.kill();let _=child.wait();return Err("Instalação excedeu o limite de tempo.".into());}std::thread::sleep(std::time::Duration::from_millis(500));}
 }
 let exe=candidate.filter(|p|p.is_file()).unwrap_or_else(||std::path::PathBuf::from("ollama.exe"));
 let _=std::process::Command::new(exe).arg("serve").env("OLLAMA_HOST","127.0.0.1:11434").creation_flags(0x08000000).stdout(std::process::Stdio::null()).stderr(std::process::Stdio::null()).spawn();
 Ok(())
 }).await.map_err(|_|"Falha na instalação.")??;
 }
 let ready=tauri::async_runtime::spawn_blocking(||{let start=std::time::Instant::now();while start.elapsed().as_secs()<45{if std::net::TcpStream::connect_timeout(&"127.0.0.1:11434".parse().unwrap(),std::time::Duration::from_secs(1)).is_ok(){return true;}std::thread::sleep(std::time::Duration::from_millis(500));}false}).await.map_err(|_|"Falha na inicialização.")?;
 if !ready{return Err("Ollama foi instalado, mas não iniciou. Reabra o aplicativo ou tente de novo.".into());}
 let response=client.post("http://127.0.0.1:11434/api/pull").json(&json!({"model":"qwen2.5:1.5b","stream":false})).send().await.map_err(|_|"Não foi possível baixar o modelo local.")?;
 if !response.status().is_success(){return Err(format!("Download do modelo: HTTP {}",response.status().as_u16()));}
 let body:Value=response.json().await.map_err(|_|"Resposta de download inválida.")?;
 if body["status"]!="success"{return Err("O download não foi confirmado.".into());}
 return Ok("qwen2.5:1.5b".into());
 }
 #[cfg(not(target_os="windows"))]
 {Err("Instalação guiada disponível nesta versão apenas no Windows.".into())}
}
fn main(){tauri::Builder::default().invoke_handler(tauri::generate_handler![ask_ai,search_references,open_reference,transcribe_audio,generate_image,neural_voice,publish_site,video_start,video_status,chrome_audit,local_media,advanced_local,ollama_models,setup_local_ai]).run(tauri::generate_context!()).expect("error running Formia");}
