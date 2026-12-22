@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
if "%~1"=="" goto usage
if /I not "%~x1"==".uproject" goto usage
if not exist "%~f1" goto usage
if not exist "%~dp0GeceMuze\GeceMuze.uplugin" goto missing
if not exist "%~dp0GeceMuze\Hazir\T_Gece.png" goto missing
if not exist "%~dp0GeceMuze\Hazir\SM_Hol.fbx" goto missing
if not exist "%~dp1Content\" goto usage
set "OUT=%~dp1Plugins\GeceMuze"
if exist "%OUT%" goto existing
echo.
echo  Gece Ziyaretçisi - Müze holü, UE5
echo  Hedef: "%OUT%"
echo  Unreal kapalı olmalı. Third Person Blueprint projesi kullandığından emin ol.
echo  Sadece GeceMuze klasörü eklenir.
choice /C EH /M " Kopyalamak istiyor musun?"
if errorlevel 2 exit /b 0
mkdir "%OUT%" || goto failed
robocopy "%~dp0GeceMuze" "%OUT%" /E /R:1 /W:1 /XJ /XD __pycache__ /XF *.pyc /NJH /NFL /NDL /NP
if errorlevel 8 goto failed
echo.
echo  Eklenti kopyalandı. Projeyi aç ve Tools menüsünden
echo  Execute Python Script ile aşağıdaki dosyayı çalıştır.
echo  "%OUT%\MuzeyiKur.py"
pause
exit /b 0
:usage
echo  Önce yeni bir Third Person Blueprint projesi oluştur ve editörü kapat.
echo  Projenin .uproject dosyasını Kur.cmd üzerine sürükle.
pause
exit /b 1
:missing
echo  Dosyalar eksik. Önce ZIP dosyasını bir klasöre tamamen çıkar.
pause
exit /b 1
:existing
echo  Bu projede GeceMuze zaten var. Mevcut dosyalara dokunulmadı.
echo  "%OUT%"
pause
exit /b 1
:failed
echo  Kopyalama tamamlanamadı. Elle kurulum için README.md dosyasına bak.
pause
exit /b 1
