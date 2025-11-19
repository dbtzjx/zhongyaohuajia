@echo off
chcp 65001 >nul
echo ========================================
echo 中药划价系统 - Windows 7 兼容版打包程序
echo ========================================
echo.
echo 注意：此脚本需要在 Python 3.8 环境下运行
echo 请确保已激活 Python 3.8 虚拟环境
echo.

REM 检查 Python 版本
python --version | findstr "3.8" >nul
if %errorlevel% neq 0 (
    echo [错误] 当前 Python 版本不是 3.8
    echo 请使用 Python 3.8 创建虚拟环境：
    echo   python3.8 -m venv .venv_win7
    echo   .venv_win7\Scripts\activate
    echo.
    pause
    exit /b 1
)

echo [检查] Python 版本正确
echo.

REM 检查依赖是否安装
python -c "import fastapi" 2>nul
if %errorlevel% neq 0 (
    echo [提示] 检测到依赖未安装，正在安装...
    pip install -r requirements-win7.txt
    if %errorlevel% neq 0 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
    echo [完成] 依赖安装完成
    echo.
)

REM 检查 PyInstaller
python -c "import PyInstaller" 2>nul
if %errorlevel% neq 0 (
    echo [提示] PyInstaller 未安装，正在安装...
    pip install pyinstaller==5.13.2
    if %errorlevel% neq 0 (
        echo [错误] PyInstaller 安装失败
        pause
        exit /b 1
    )
)

echo [1/4] 清理旧的打包文件...
if exist "dist" rd /s /q "dist"
if exist "build" rd /s /q "build"

echo [2/4] 开始打包程序（这可能需要几分钟）...
python -m PyInstaller --clean --noconfirm app.spec

if %errorlevel% neq 0 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo [3/4] 创建数据目录...
if not exist "dist\中药划价系统\data" mkdir "dist\中药划价系统\data"

echo [4/4] 复制使用说明...
copy /y "使用说明.md" "dist\中药划价系统\" >nul
copy /y "Windows7兼容性分析.md" "dist\中药划价系统\" >nul

echo.
echo ========================================
echo 打包完成！
echo ========================================
echo.
echo 程序位置: dist\中药划价系统\
echo 主程序: 中药划价系统.exe
echo.
echo 此版本已针对 Windows 7 优化
echo 请确保目标系统已安装：
echo   - Visual C++ Redistributable 2015-2022
echo   - Windows 7 SP1 及重要更新
echo.
echo 详细说明请查看: Windows7兼容性分析.md
echo.
pause

