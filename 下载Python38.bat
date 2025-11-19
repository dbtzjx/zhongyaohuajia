@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   Python 3.8.10 下载助手
echo ========================================
echo.
echo 正在打开 Python 3.8.10 下载页面...
echo.
echo 如果浏览器未自动打开，请手动访问：
echo https://www.python.org/ftp/python/3.8.10/python-3.8.10-amd64.exe
echo.
echo 或者访问官方页面：
echo https://www.python.org/downloads/release/python-3810/
echo.

REM 尝试打开下载链接
start https://www.python.org/ftp/python/3.8.10/python-3.8.10-amd64.exe

timeout /t 3 >nul

echo.
echo ========================================
echo   安装说明
echo ========================================
echo.
echo 1. 下载完成后，运行 python-3.8.10-amd64.exe
echo.
echo 2. 安装时务必勾选：
echo    [√] Add Python 3.8 to PATH
echo.
echo 3. 点击 "Install Now" 完成安装
echo.
echo 4. 安装完成后，运行 "开始打包.bat" 继续
echo.
echo ========================================
echo.
pause

