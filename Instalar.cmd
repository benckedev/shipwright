@echo off
setlocal
cd /d "%~dp0"
where uv.exe >nul 2>&1
if not errorlevel 1 (
  uv run --no-project --script install.py
) else (
  where py.exe >nul 2>&1
  if errorlevel 1 (
    echo Instale uv em https://docs.astral.sh/uv/ e tente novamente.
    pause
    exit /b 1
  )
  py -3 -B install.py
)
set "result=%errorlevel%"
pause
exit /b %result%
