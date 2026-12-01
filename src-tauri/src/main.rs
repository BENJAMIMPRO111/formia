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
fn main(){tauri::Builder::default().invoke_handler(tauri::generate_handler![ask_ai]).run(tauri::generate_context!()).expect("error running Formia");}
