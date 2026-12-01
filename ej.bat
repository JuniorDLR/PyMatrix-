@echo off
setlocal
set "ROOT=%~dp0"
if exist "%ROOT%venv\Scripts\python.exe" (
    "%ROOT%venv\Scripts\python.exe" "%ROOT%main.py" %*
) else (
    uv run --offline --link-mode=copy --python 3.12 --with-requirements "%ROOT%requirements.txt" python "%ROOT%main.py" %*
)
