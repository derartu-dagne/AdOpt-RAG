$ErrorActionPreference = "Stop"
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env. Review DEVICE and ENABLE_LLM before continuing."
}
Write-Host "Starting FastAPI and Streamlit in separate windows..."
Start-Process powershell -ArgumentList '-NoExit','-Command','uvicorn app.main:app --host 127.0.0.1 --port 8000'
Start-Sleep -Seconds 3
Start-Process powershell -ArgumentList '-NoExit','-Command','streamlit run frontend/streamlit_app.py'
