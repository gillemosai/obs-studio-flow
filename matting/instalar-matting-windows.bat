@echo off
chcp 65001 >nul
setlocal
REM ===========================================================================
REM  Studio Flow Matting - instalador Windows
REM  Requer Python 3.10 a 3.13 (python.org, marque "Add python.exe to PATH")
REM ===========================================================================
set "AQUI=%~dp0"
set "VENV=%AQUI%.venv"

echo.
echo  Studio Flow Matting - instalador Windows
echo  ----------------------------------------

where py >nul 2>nul && (set "PY=py -3") || (set "PY=python")
%PY% --version >nul 2>nul || (
  echo  [ERRO] Python nao encontrado. Instale em https://www.python.org/downloads/
  echo         e marque a opcao "Add python.exe to PATH".
  pause & exit /b 1
)

echo  Criando ambiente Python...
%PY% -m venv "%VENV%" || (echo  [ERRO] Falha ao criar o ambiente. & pause & exit /b 1)
"%VENV%\Scripts\python.exe" -m pip install -q --upgrade pip

echo  Instalando PyTorch com CUDA (placa NVIDIA, ~2,5 GB, pode demorar)...
"%VENV%\Scripts\pip.exe" install -q torch --index-url https://download.pytorch.org/whl/cu126 || (
  echo  CUDA indisponivel, instalando versao para processador...
  "%VENV%\Scripts\pip.exe" install -q torch
)
"%VENV%\Scripts\pip.exe" install -q opencv-python numpy pyvirtualcam
"%VENV%\Scripts\python.exe" -c "import torch; print(' PyTorch', torch.__version__, '| GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'NAO encontrada (vai usar o processador)')"

"%VENV%\Scripts\python.exe" "%AQUI%studio_flow_matting.py" --baixar-modelos

echo.
echo  Pronto!
echo   1) Feche a camera virtual do OBS se estiver ligada.
echo   2) Rode iniciar-matting.bat
echo   3) No OBS, na fonte da webcam, escolha o dispositivo "OBS Virtual Camera".
echo.
pause
