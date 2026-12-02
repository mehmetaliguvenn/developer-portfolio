@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "bk=%~f1"
echo Once TekHak sunucusunu kapatin.
if defined bk goto confirm
set /p "bk=Yedek .sqlite3 dosyasinin tam yolunu girin: "
set "bk=%bk:"=%"
:confirm
if not exist "%bk%" goto missing
echo Secilen yedek: "%bk%"
choice /c EH /n /m "Mevcut veriler arsivlenip bu yedek kullanilsin mi? [E/H] "
if errorlevel 2 exit /b 0
call "%~dp0BASLAT.cmd" --no-browser --restore "%bk%"
pause
exit /b
:missing
echo Dosya bulunamadi.
pause
exit /b 1
