@echo off
cd /d "%~dp0"

REM Utiliza o ambiente virtual local instalado em .venv.
if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado.
    echo Execute primeiro atualizar_ambiente.bat para instalar dependencias.
    pause
    exit /b 1
)

set "PYTHON_EXEC=.venv\Scripts\python.exe"

echo Iniciando o sistema de Gestao de Equipamentos...
"%PYTHON_EXEC%" -m streamlit run app.py
if errorlevel 1 (
    echo.
    echo Erro ao iniciar o Streamlit. Verifique se o ambiente foi atualizado corretamente.
    pause
    exit /b 1
)

echo.
echo Aplicacao encerrada.
pause