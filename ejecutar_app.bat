@echo off
setlocal
cd /d "%~dp0"
if not exist ".setup_tmp" mkdir ".setup_tmp"
set "TEMP=%CD%\.setup_tmp"
set "TMP=%CD%\.setup_tmp"

if not exist "entorno\Scripts\python.exe" (
    py -3 -m venv entorno
    if errorlevel 1 (
        echo No se pudo crear el entorno virtual. Instala Python 3.10 o posterior.
        pause
        exit /b 1
    )
)

if not exist "entorno\Scripts\pip3.exe" (
    "entorno\Scripts\python.exe" -m ensurepip --upgrade
    if errorlevel 1 (
        echo No se pudo preparar pip dentro de entorno\.
        pause
        exit /b 1
    )
)

"entorno\Scripts\python.exe" -m pip install -r "requeriments\requirements.txt"
if errorlevel 1 (
    echo No se pudieron instalar las dependencias. Revisa tu conexion a internet.
    pause
    exit /b 1
)

"entorno\Scripts\python.exe" -m streamlit run app.py
