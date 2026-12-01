//! Portable llama.cpp CPU runtime. No WinGet, external daemon or shared cloud key.
use serde_json::{json,Value};
use sha2::{Digest,Sha256};
use std::{fs::{self,File},io::{Read,Write},path::{Path,PathBuf},process::{Child,Command,Stdio},sync::atomic::{AtomicBool,Ordering},time::{Duration,Instant}};
use tauri::{AppHandle,Emitter,Manager};
static DOWNLOADING:AtomicBool=AtomicBool::new(false);
static CANCEL:AtomicBool=AtomicBool::new(false);
struct DownloadGuard;
impl Drop for DownloadGuard{fn drop(&mut self){DOWNLOADING.store(false,Ordering::SeqCst);}}
struct Model{repo:&'static str,file:&'static str,sha:&'static str}
fn model(id:&str)->Result<Model,String>{
 match id{
 "qwen2.5:0.5b"=>Ok(Model{repo:"Qwen2.5-0.5B-Instruct-GGUF",file:"qwen2.5-0.5b-instruct-q4_k_m.gguf",sha:"74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"}),
 "qwen2.5:1.5b"=>Ok(Model{repo:"Qwen2.5-1.5B-Instruct-GGUF",file:"qwen2.5-1.5b-instruct-q4_k_m.gguf",sha:"6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"}),
 _=>Err("Modelo não incluído no catálogo portátil.".into())}
}
fn model_path(app:&AppHandle,m:&Model)->Result<PathBuf,String>{let dir=app.path().app_local_data_dir().map_err(|e|e.to_string())?.join("models");fs::create_dir_all(&dir).map_err(|e|e.to_string())?;Ok(dir.join(m.file))}
fn engine_path()->Result<PathBuf,String>{
 let exe=std::env::current_exe().map_err(|e|e.to_string())?;
 let path=exe.parent().ok_or("Pasta do aplicativo indisponível.")?.join("engine").join(if cfg!(windows){"llama-server.exe"}else{"llama-server"});
 if !path.is_file(){return Err("Motor portátil ausente. Extraia a pasta completa do pacote Windows, incluindo engine.".into())}Ok(path)
}
fn valid_hash(path:&Path,expected:&str)->Result<bool,String>{let mut file=File::open(path).map_err(|e|e.to_string())?;let mut hash=Sha256::new();let mut buf=vec![0;1024*1024];loop{let n=file.read(&mut buf).map_err(|e|e.to_string())?;if n==0{break}hash.update(&buf[..n]);}Ok(format!("{:x}",hash.finalize())==expected)}
#[tauri::command]
pub fn native_models(app:AppHandle)->Vec<String>{["qwen2.5:0.5b","qwen2.5:1.5b"].iter().filter_map(|id|{let m=model(id).ok()?;let p=model_path(&app,&m).ok()?;if p.is_file(){Some((*id).into())}else{None}}).collect()}
#[tauri::command]
pub fn cancel_native_setup(){CANCEL.store(true,Ordering::SeqCst);}
#[tauri::command]
pub async fn setup_native_ai(app:AppHandle,id:String)->Result<String,String>{
 let _engine=engine_path()?;let m=model(&id)?;
 if DOWNLOADING.swap(true,Ordering::SeqCst){return Err("Já existe um download em andamento.".into())}let _guard=DownloadGuard;CANCEL.store(false,Ordering::SeqCst);
 let path=model_path(&app,&m)?;
 if path.is_file(){let p=path.clone();let expected=m.sha;let _=app.emit("local-setup-progress",json!({"stage":"checking","message":"Verificando integridade do modelo instalado."}));if tauri::async_runtime::spawn_blocking(move||valid_hash(&p,expected)).await.map_err(|e|e.to_string())??{let _=app.emit("local-setup-progress",json!({"stage":"ready","message":"Modelo verificado."}));return Ok(id)}fs::remove_file(&path).map_err(|e|e.to_string())?;}
 let part=path.with_extension("part");let mut offset=fs::metadata(&part).map(|x|x.len()).unwrap_or(0);if offset>2_000_000_000{fs::remove_file(&part).map_err(|e|e.to_string())?;offset=0}
 let client=reqwest::Client::builder().connect_timeout(Duration::from_secs(15)).read_timeout(Duration::from_secs(90)).redirect(reqwest::redirect::Policy::limited(6)).build().map_err(|e|e.to_string())?;
 let url=format!("https://huggingface.co/Qwen/{}/resolve/main/{}",m.repo,m.file);
 let mut request=client.get(url);if offset>0{request=request.header("Range",format!("bytes={}-",offset));}
 let mut response=request.send().await.map_err(|_|"Não foi possível acessar o Hugging Face. O download parcial será mantido.")?;
 if response.status().as_u16()==416{let p=part.clone();let sha=m.sha;if tauri::async_runtime::spawn_blocking(move||valid_hash(&p,sha)).await.map_err(|e|e.to_string())??{fs::rename(&part,&path).map_err(|e|e.to_string())?;return Ok(id)}fs::remove_file(&part).map_err(|e|e.to_string())?;return Err("Download parcial inválido. Tente novamente.".into())}
 if !response.status().is_success(){return Err(format!("Download HTTP {}.",response.status().as_u16()))}
 let resumed=response.status().as_u16()==206&&offset>0;
 if resumed{let range=response.headers().get("content-range").and_then(|v|v.to_str().ok()).unwrap_or("");if !range.starts_with(&format!("bytes {}-",offset)){return Err("O servidor retornou uma faixa inválida.".into())}}else{offset=0;}
 let total=response.content_length().map(|n|n+offset).unwrap_or(0);if total>2_000_000_000{return Err("Modelo maior que o permitido.".into())}
 let mut file=fs::OpenOptions::new().create(true).write(true).append(resumed).truncate(!resumed).open(&part).map_err(|e|e.to_string())?;
 let mut completed=offset;let started=Instant::now();let mut last=Instant::now()-Duration::from_secs(1);
 let _=app.emit("local-setup-progress",json!({"stage":"download","message":"Baixando modelo oficial Qwen","completed":completed,"total":total,"elapsed":0}));
 while let Some(chunk)=response.chunk().await.map_err(|_|"Download interrompido. Clique novamente para retomar.")?{
 if CANCEL.load(Ordering::SeqCst){return Err("Download pausado. Clique novamente para retomar.".into())}
 completed+=chunk.len() as u64;if completed>2_000_000_000{return Err("Modelo maior que o permitido.".into())}
 file.write_all(&chunk).map_err(|e|format!("Não foi possível gravar o modelo: {e}"))?;
 if last.elapsed()>Duration::from_millis(250){let _=app.emit("local-setup-progress",json!({"stage":"download","message":"Baixando modelo oficial Qwen","completed":completed,"total":total,"elapsed":started.elapsed().as_secs()}));last=Instant::now();}
 }
 file.sync_all().map_err(|e|e.to_string())?;drop(file);
 let _=app.emit("local-setup-progress",json!({"stage":"checking","message":"Verificando SHA-256 do modelo."}));
 let p=part.clone();let sha=m.sha;if !tauri::async_runtime::spawn_blocking(move||valid_hash(&p,sha)).await.map_err(|e|e.to_string())??{let _=fs::remove_file(&part);return Err("Arquivo não corresponde ao SHA-256 oficial. Download descartado.".into())}
 fs::rename(&part,&path).map_err(|e|e.to_string())?;
 let _=app.emit("local-setup-progress",json!({"stage":"ready","message":"Modelo baixado e verificado."}));Ok(id)
}
struct Engine{child:Child,port:u16,key:String,model:String}
impl Drop for Engine{fn drop(&mut self){let _=self.child.kill();let _=self.child.wait();}}
#[derive(Default)]
pub struct EngineState(tokio::sync::Mutex<Option<Engine>>);
impl EngineState{pub fn stop(&self){if let Ok(mut e)=self.0.try_lock(){*e=None;}}}
#[tauri::command]
pub async fn native_chat(app:AppHandle,state:tauri::State<'_,EngineState>,id:String,messages:Vec<Value>,max_tokens:u32,json_mode:bool)->Result<String,String>{
 if messages.len()>24||messages.iter().map(|m|m.to_string().len()).sum::<usize>()>80_000{return Err("Contexto local grande demais.".into())}
 let m=model(&id)?;let path=model_path(&app,&m)?;if !path.is_file(){return Err("Ative a IA local para baixar este modelo.".into())}
 let _=app.emit("native-chat-progress",json!({"stage":"loading","message":"Carregando modelo na memória…"}));
 let mut guard=state.0.lock().await;
 let reuse=guard.as_mut().map(|e|e.model==id&&matches!(e.child.try_wait(),Ok(None))).unwrap_or(false);
 if !reuse{
 *guard=None;let bin=engine_path()?;let port=std::net::TcpListener::bind("127.0.0.1:0").map_err(|e|e.to_string())?.local_addr().map_err(|e|e.to_string())?.port();
 let key=uuid::Uuid::new_v4().to_string();let threads=std::thread::available_parallelism().map(|x|x.get().saturating_sub(1).clamp(1,4)).unwrap_or(2).to_string();
 let mut cmd=Command::new(&bin);cmd.current_dir(bin.parent().ok_or("Pasta do motor inválida.")?).args(["-m"]).arg(path).args(["--host","127.0.0.1","--port",&port.to_string(),"--api-key",&key,"-c","4096","-ngl","0","-t",&threads,"--parallel","1"]).stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null());
 #[cfg(windows)]{use std::os::windows::process::CommandExt;cmd.creation_flags(0x08000000);}
 let child=cmd.spawn().map_err(|e|format!("Não foi possível iniciar o motor local: {e}"))?;
 *guard=Some(Engine{child,port,key,model:id.clone()});
 }
 let e=guard.as_mut().ok_or("Motor indisponível.")?;let url=format!("http://127.0.0.1:{}",e.port);let client=reqwest::Client::builder().connect_timeout(Duration::from_secs(2)).timeout(Duration::from_secs(240)).redirect(reqwest::redirect::Policy::none()).no_proxy().build().map_err(|x|x.to_string())?;
 let start=Instant::now();loop{if !matches!(e.child.try_wait(),Ok(None)){return Err("Motor local encerrou. Verifique memória e compatibilidade da CPU.".into())}if client.get(format!("{url}/health")).bearer_auth(&e.key).timeout(Duration::from_secs(2)).send().await.map(|r|r.status().is_success()).unwrap_or(false){break}if start.elapsed()>Duration::from_secs(90){return Err("Motor local demorou para carregar.".into())}tokio::time::sleep(Duration::from_millis(350)).await}
 let _=app.emit("native-chat-progress",json!({"stage":"generating","message":"IA local gerando resposta na CPU…"}));
 let mut payload=json!({"model":id,"messages":messages,"max_tokens":max_tokens.clamp(64,1200),"temperature":0.3,"stream":false});
 if json_mode{payload["response_format"]=json!({"type":"json_object"});}
 let response=client.post(format!("{url}/v1/chat/completions")).bearer_auth(&e.key).json(&payload).send().await.map_err(|_|"Falha ou tempo limite na geração local.")?;
 if !response.status().is_success(){return Err(format!("Motor local HTTP {}.",response.status().as_u16()))}
 let body:Value=response.json().await.map_err(|_|"Resposta local inválida.")?;
 body["choices"][0]["message"]["content"].as_str().filter(|s|!s.trim().is_empty()).map(str::to_owned).ok_or("Modelo retornou resposta vazia.".into())
}
