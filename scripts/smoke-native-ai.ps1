$ErrorActionPreference = "Stop"
$model = Join-Path $PWD "qwen-smoke.gguf"
$url = "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf"
& curl.exe --fail --location --retry 3 --output $model $url
if ($LASTEXITCODE -ne 0) { throw "Model download failed" }
if ((Get-FileHash $model -Algorithm SHA256).Hash.ToLower() -ne "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db") { throw "Model SHA256 mismatch" }
$key = [Guid]::NewGuid().ToString()
$port = 49381
$exe = (Resolve-Path "portable/engine/llama-server.exe").Path
$process = Start-Process -FilePath $exe -WorkingDirectory (Split-Path $exe) -ArgumentList @("-m", ('"' + $model + '"'), "--host", "127.0.0.1", "--port", "$port", "--api-key", $key, "-c", "2048", "-ngl", "0", "-t", "2", "--parallel", "1") -RedirectStandardOutput native-stdout.log -RedirectStandardError native-stderr.log -PassThru
try {
  $headers = @{ Authorization = "Bearer $key" }
  $ready = $false
  for ($i=0; $i -lt 90; $i++) {
    if ($process.HasExited) { throw "Native inference engine exited early" }
    try {
      $health = Invoke-RestMethod -Uri "http://127.0.0.1:$port/health" -Headers $headers -TimeoutSec 2
      if ($health.status -eq "ok") { $ready = $true; break }
    } catch {}
    Start-Sleep -Seconds 1
  }
  if (!$ready) { throw "Native inference engine not ready" }
  $payload = @{
    model = "qwen2.5:0.5b"
    messages = @(@{role="system";content="Reply only with a JSON object."},@{role="user";content='Return a JSON object with a field greeting containing a short greeting.'})
    max_tokens = 80
    temperature = 0
    stream = $false
    response_format = @{type="json_object"}
  } | ConvertTo-Json -Depth 8 -Compress
  $response = Invoke-RestMethod -Uri "http://127.0.0.1:$port/v1/chat/completions" -Method Post -Headers $headers -ContentType "application/json" -Body $payload -TimeoutSec 180
  $answer = $response.choices[0].message.content
  if ([string]::IsNullOrWhiteSpace($answer)) { throw "Native inference returned no content" }
  $parsed = ConvertFrom-Json $answer -ErrorAction Stop
  if ($null -eq $parsed -or $parsed -isnot [PSCustomObject]) { throw "Native inference did not return a JSON object" }
  Write-Host "REAL NATIVE INFERENCE PASSED: $answer"
} finally {
  if (!$process.HasExited) { Stop-Process -Id $process.Id -Force }
  Get-Content native-stderr.log -Tail 30 -ErrorAction SilentlyContinue
  Remove-Item $model -Force -ErrorAction SilentlyContinue
}
