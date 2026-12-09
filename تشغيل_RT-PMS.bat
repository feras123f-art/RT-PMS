@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title RT-PMS - نظام مراقبة المرضى

echo ==========================================
echo       RT-PMS - نظام مراقبة المرضى
echo ==========================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    set "PYTHON=py -3"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo لم يتم العثور على Python.
        echo ثبّت Python 3.10 أو أحدث ثم أعد تشغيل هذا الملف.
        echo أثناء التثبيت فعّل خيار Add Python to PATH.
        pause
        exit /b 1
    )
    set "PYTHON=python"
)

if not exist ".venv\Scripts\python.exe" (
    echo إنشاء بيئة التشغيل لأول مرة...
    %PYTHON% -m venv .venv
    if errorlevel 1 goto error
)

".venv\\Scripts\\python.exe" -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 goto version_error

echo التحقق من المكتبات المطلوبة...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto error

echo.
echo تشغيل RT-PMS وفتح المتصفح...
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
if errorlevel 1 goto error
goto end

:version_error
echo.
echo إصدار Python أقدم من 3.10. ثبّت Python 3.10 أو أحدث ثم أعد المحاولة.
pause
exit /b 1

:error
echo.
echo حدث خطأ أثناء التجهيز أو التشغيل.
echo تأكد من تثبيت Python 3.10 أو أحدث واتصال الإنترنت عند أول تشغيل.
pause
exit /b 1

:end
endlocal
