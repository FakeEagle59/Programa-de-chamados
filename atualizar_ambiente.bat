@echo off
cd /d "%~dp0"

echo Atualizando o ambiente do sistema de Gestao de Equipamentos...

REM Cria um ambiente virtual local se ainda nao existir.
if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente virtual em .venv ...
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo Erro ao criar o ambiente virtual. Verifique se o Python esta instalado e acessivel.
        pause
        exit /b 1
    )
)

set "PYTHON_EXEC=.venv\Scripts\python.exe"

echo Atualizando pip...
"%PYTHON_EXEC%" -m pip install --upgrade pip
if errorlevel 1 (
    echo.
    echo Erro ao atualizar o pip.
    pause
    exit /b 1
)

echo Instalando dependencias...
if exist requirements.txt (
    "%PYTHON_EXEC%" -m pip install -r requirements.txt
) else (
    "%PYTHON_EXEC%" -m pip install streamlit pandas openpyxl
)
if errorlevel 1 (
    echo.
    echo Erro ao instalar as dependencias. Verifique o arquivo requirements.txt ou a conexao com a internet.
    pause
    exit /b 1
)

echo.
echo Atualizacao concluida. Agora voce pode iniciar o sistema com iniciar_sistema.bat
pause