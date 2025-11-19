@echo off
chcp 65001 >nul
cd /d "%~dp0"
cd dist

echo.
echo ========================================
echo   中药划价系统
echo ========================================
echo.
echo 正在启动程序...
echo 程序将在浏览器中自动打开 http://127.0.0.1:8000
echo.
echo 按 Ctrl+C 可以停止程序
echo.
echo ========================================
echo.

中药划价系统.exe

pause

