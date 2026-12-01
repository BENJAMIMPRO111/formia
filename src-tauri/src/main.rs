#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use serde_json::{json,Value};
#[tauri::command]
async fn ask_ai(provider:String, model:String, key:String, messages:Vec<Value>) -> Result<String,String>{
 if model.trim().is_empty() || messages.len()>24 || messages.iter().map(|v|v.to_string().len()).sum::<usize>()>1_000_000 {return Err("Configuração ou contexto inválido.".into());}
 let url=match provider.as_str(){"openai"=>"https://api.openai.com/v1/chat/completions","ollama"=>"http://127.0.0.1:11434/v1/chat/completions",_=>return Err("Provedor inválido.".into())};
 if provider=="openai" && key.trim().is_empty(){return Err("Informe a chave de API nas configurações.".into());}
 let client=reqwest::Client::builder().timeout(std::time::Duration::from_secs(180)).redirect(reqwest::redirect::Policy::none()).build().map_err(|_|"Falha ao iniciar conexão.")?;
 let mut request=client.post(url).json(&json!({"model":model,"messages":messages,"stream":false}));
 if provider=="openai"{request=request.bearer_auth(key);}
 let response=request.send().await.map_err(|_|"Não foi possível conectar ao provedor. Verifique a internet ou o Ollama.")?;
 let status=response.status();
 if !status.is_success(){return Err(format!("O provedor retornou HTTP {}. Verifique modelo, chave e créditos.",status.as_u16()));}
 let body:Value=response.json().await.map_err(|_|"Resposta inválida do provedor.")?;
 body["choices"][0]["message"]["content"].as_str().map(str::to_owned).ok_or_else(||"Resposta sem texto.".into())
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
fn main(){tauri::Builder::default().invoke_handler(tauri::generate_handler![ask_ai,search_references,open_reference]).run(tauri::generate_context!()).expect("error running Formia");}
