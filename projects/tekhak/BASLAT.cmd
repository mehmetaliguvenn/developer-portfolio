@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
if exist "calistirici\python.exe" goto portable
where py >nul 2>nul
if not errorlevel 1 goto launcher
where python >nul 2>nul
if not errorlevel 1 goto system
echo Calistirici bulunamadi. Windows x64 Release ZIP dosyasini tamamen ayiklayin.
set "rc=1"
goto done
:portable
"calistirici\python.exe" -X utf8 -B "uygulama\server.py" %*
goto result
:launcher
py -3 -X utf8 -B "uygulama\server.py" %*
goto result
:system
python -X utf8 -B "uygulama\server.py" %*
:result
set "rc=%errorlevel%"
:done
popd
if not "%rc%"=="0" if not defined TEKHAK_TEST pause
exit /b %rc%
