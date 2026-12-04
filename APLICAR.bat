@echo off
chcp 65001 >nul
echo ============================================================
echo   Dante's Inferno (PS3) - Traducao PT-BR
echo ============================================================
echo.
echo Arraste aqui a pasta USRDIR do jogo (dentro de PS3_GAME)
echo e aperte Enter. Exemplo:
echo   D:\RPCS3\games\BLUS30405\PS3_GAME\USRDIR
echo.
set /p USRDIR="Pasta USRDIR: "
python "%~dp0aplicar_traducao.py" %USRDIR%
echo.
pause
