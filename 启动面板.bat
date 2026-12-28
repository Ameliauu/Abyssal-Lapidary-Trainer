@echo off
setlocal
set "HERE=%~dp0"
where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw "%HERE%panel\trainer.py"
) else (
    start "" pyw -3 "%HERE%panel\trainer.py"
)
