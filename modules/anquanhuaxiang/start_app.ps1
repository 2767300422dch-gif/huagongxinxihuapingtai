$ErrorActionPreference = "Stop"

$py = "C:\Users\DCH\AppData\Local\Programs\Python\Python310\python.exe"
$proj = "C:\Users\DCH\Desktop\anquanhuaxiang"
$host = "0.0.0.0"
$port = "5080"

if (-not (Test-Path $py)) {
  Write-Host "Python not found: $py" -ForegroundColor Red
  exit 1
}

Set-Location $proj

& $py -c "import flask, openpyxl; print('Dependency check OK')"

Write-Host "Starting server..." -ForegroundColor Green
Write-Host "Open one of these URLs in browser:" -ForegroundColor Yellow
Write-Host "http://127.0.0.1:$port" -ForegroundColor Yellow
Write-Host "http://localhost:$port" -ForegroundColor Yellow

$env:APP_HOST = $host
$env:APP_PORT = $port

& $py app.py
