@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   安装 Windows 7 兼容版依赖
echo ========================================
echo.
echo 此过程可能需要几分钟，请耐心等待...
echo.
echo 正在安装依赖包...
echo.

.venv_win7\Scripts\pip.exe install fastapi==0.104.1 uvicorn==0.23.2 SQLAlchemy==2.0.23 Jinja2==3.1.2 python-multipart==0.0.9 pydantic==2.5.0 pypinyin==0.49.0 httpx==0.25.0

if %errorlevel% neq 0 (
    echo.
    echo [错误] 依赖安装失败
    echo.
    echo 如果网络较慢，可以尝试使用国内镜像源：
    echo   安装依赖-镜像.bat
    echo.
    pause
    exit /b 1
)

echo.
echo [完成] 依赖安装成功
echo.
echo 接下来安装 PyInstaller...
.venv_win7\Scripts\pip.exe install pyinstaller==5.13.2

if %errorlevel% neq 0 (
    echo [错误] PyInstaller 安装失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo   所有依赖安装完成！
echo ========================================
echo.
echo 现在可以运行打包脚本了
echo.
pause

