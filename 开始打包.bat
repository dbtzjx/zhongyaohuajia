@echo off
chcp 65001 >nul
title 中药划价系统 - Windows 7 兼容版打包
color 0A

echo.
echo ========================================
echo   中药划价系统 - Windows 7 兼容版打包
echo ========================================
echo.
echo 此脚本将帮助您：
echo   1. 检查 Python 3.8 安装
echo   2. 创建虚拟环境
echo   3. 安装依赖包
echo   4. 打包程序
echo.
echo ========================================
echo.

REM 检查 Python 3.8
echo [步骤 1/4] 检查 Python 3.8...
echo.

set PYTHON38_CMD=

REM 检查 py launcher
where py >nul 2>&1
if %errorlevel% equ 0 (
    py -3.8 --version >nul 2>&1
    if %errorlevel% equ 0 (
        py -3.8 --version | findstr "3.8" >nul
        if %errorlevel% equ 0 (
            set PYTHON38_CMD=py -3.8
            echo   [√] 找到 Python 3.8
            py -3.8 --version
            goto :check_done
        )
    )
)

REM 检查 python3.8
where python3.8 >nul 2>&1
if %errorlevel% equ 0 (
    python3.8 --version | findstr "3.8" >nul
    if %errorlevel% equ 0 (
        set PYTHON38_CMD=python3.8
        echo   [√] 找到 Python 3.8
        python3.8 --version
        goto :check_done
    )
)

REM 检查常见路径
if exist "C:\Python38\python.exe" (
    C:\Python38\python.exe --version 2>nul | findstr "3.8" >nul
    if %errorlevel% equ 0 (
        set PYTHON38_CMD=C:\Python38\python.exe
        echo   [√] 找到 Python 3.8
        C:\Python38\python.exe --version
        goto :check_done
    )
)

if exist "C:\Program Files\Python38\python.exe" (
    "C:\Program Files\Python38\python.exe" --version 2>nul | findstr "3.8" >nul
    if %errorlevel% equ 0 (
        set PYTHON38_CMD=C:\Program Files\Python38\python.exe
        echo   [√] 找到 Python 3.8
        "C:\Program Files\Python38\python.exe" --version
        goto :check_done
    )
)

:not_found
echo   [×] 未找到 Python 3.8
echo.
echo ========================================
echo   需要安装 Python 3.8.10
echo ========================================
echo.
echo 请按照以下步骤操作：
echo.
echo 1. 下载 Python 3.8.10：
echo    https://www.python.org/ftp/python/3.8.10/python-3.8.10-amd64.exe
echo.
echo 2. 运行安装程序，务必勾选：
echo    [√] Add Python 3.8 to PATH
echo.
echo 3. 安装完成后，重新运行此脚本
echo.
echo 详细说明请查看：快速开始-Windows7.md
echo.
echo ========================================
echo.
pause
exit /b 1

:check_done
echo.
echo [步骤 2/4] 创建虚拟环境...
echo.

set VENV_PATH=.venv_win7

if exist "%VENV_PATH%" (
    echo   删除旧虚拟环境...
    rd /s /q "%VENV_PATH%"
)

echo   正在创建虚拟环境（请稍候）...
"%PYTHON38_CMD%" -m venv "%VENV_PATH%"

if %errorlevel% neq 0 (
    echo   [×] 创建虚拟环境失败
    pause
    exit /b 1
)

echo   [√] 虚拟环境创建成功
echo.

echo [步骤 3/4] 安装依赖包（这可能需要几分钟）...
echo.

set VENV_PYTHON=%VENV_PATH%\Scripts\python.exe
set VENV_PIP=%VENV_PATH%\Scripts\pip.exe

if not exist "%VENV_PYTHON%" (
    echo   [×] 虚拟环境 Python 不存在
    pause
    exit /b 1
)

echo   升级 pip...
"%VENV_PYTHON%" -m pip install --upgrade pip --quiet

echo   安装项目依赖...
"%VENV_PIP%" install -r requirements-win7.txt

if %errorlevel% neq 0 (
    echo   [×] 依赖安装失败
    echo.
    echo   提示：如果网络较慢，可以尝试使用国内镜像：
    echo   pip install -r requirements-win7.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    pause
    exit /b 1
)

echo   [√] 依赖安装成功
echo.

echo   安装 PyInstaller...
"%VENV_PIP%" install pyinstaller==5.13.2 --quiet

if %errorlevel% neq 0 (
    echo   [×] PyInstaller 安装失败
    pause
    exit /b 1
)

echo   [√] PyInstaller 安装成功
echo.

echo [步骤 4/4] 打包程序（这可能需要几分钟）...
echo.

if exist "dist" (
    echo   清理旧的打包文件...
    rd /s /q "dist"
)

if exist "build" (
    rd /s /q "build"
)

set VENV_PYINSTALLER=%VENV_PATH%\Scripts\pyinstaller.exe

echo   正在打包（请稍候）...
"%VENV_PYINSTALLER%" --clean --noconfirm app.spec

if %errorlevel% neq 0 (
    echo   [×] 打包失败
    pause
    exit /b 1
)

echo.
echo   整理打包文件...
if not exist "dist\中药划价系统\data" mkdir "dist\中药划价系统\data"

copy /y "使用说明.md" "dist\中药划价系统\" >nul 2>&1
copy /y "Windows7兼容性分析.md" "dist\中药划价系统\" >nul 2>&1
copy /y "Windows7部署指南.md" "dist\中药划价系统\" >nul 2>&1

echo.
echo ========================================
echo   打包完成！
echo ========================================
echo.
echo 程序位置: dist\中药划价系统\
echo 主程序: 中药划价系统.exe
echo.
echo 此版本已针对 Windows 7 优化
echo.
echo 部署到 Windows 7 系统时，请确保：
echo   - 已安装 Visual C++ Redistributable 2015-2022
echo   - Windows 7 SP1 及重要更新
echo.
echo 详细说明请查看: Windows7部署指南.md
echo.
echo ========================================
echo.
pause

