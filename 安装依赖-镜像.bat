@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   安装 Windows 7 兼容版依赖（使用镜像源）
echo ========================================
echo.
echo 使用清华大学镜像源加速下载...
echo 此过程可能需要几分钟，请耐心等待...
echo.

.venv_win7\Scripts\pip.exe install fastapi==0.104.1 uvicorn==0.23.2 SQLAlchemy==2.0.23 Jinja2==3.1.2 python-multipart==0.0.9 pydantic==2.5.0 pypinyin==0.49.0 httpx==0.25.0 -i https://pypi.tuna.tsinghua.edu.cn/simple

if %errorlevel% neq 0 (
    echo.
    echo [错误] 依赖安装失败
    echo.
    echo 如果镜像源也有问题，请尝试：
    echo   1. 检查网络连接
    echo   2. 使用官方源：安装依赖.bat
    echo.
    pause
    exit /b 1
)

echo.
echo [完成] 依赖安装成功
echo.
echo 接下来安装 PyInstaller...
.venv_win7\Scripts\pip.exe install pyinstaller==5.13.2 -i https://pypi.tuna.tsinghua.edu.cn/simple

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

