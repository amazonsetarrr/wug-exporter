@echo off
echo Starting WUG Prometheus Exporter...

REM Load environment variables from .env file
for /f "tokens=1,2 delims==" %%a in (.env) do set %%a=%%b

REM Start the FastAPI service
uvicorn app:app --host 0.0.0.0 --port 8000