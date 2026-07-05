@echo off
set NVIDIA_API_KEY=test-key
set COGNEE_LLM_MODEL=meta/llama-3.1-8b-instruct
start /B "" "D:\cognitionOS\cognitionos\backend\venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8096 --log-level warning
timeout /t 8 /nobreak > nul
curl -s --max-time 5 http://localhost:8096/health
echo.
