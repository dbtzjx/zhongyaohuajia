@echo off
chcp 65001 >nul
echo ========================================
echo 中药划价系统 - Windows 7 兼容版打包工具
echo ========================================
echo.

REM 检查 Python 3.8
echo [1/6] 检查 Python 3.8 安装...
echo.

set PYTHON38_FOUND=0
set PYTHON38_PATH=

REM 检查 py launcher
py -3.8 --version >nul 2>&1
if %errorlevel% equ 0 (
    py -3.8 --version | findstr "3.8" >nul
    if %errorlevel% equ 0 (
        set PYTHON38_FOUND=1
        set PYTHON38_PATH=py -3.8
        echo   找到 Python 3.8: py -3.8
        py -3.8 --version
        goto :found_python
    )
)

REM 检查常见安装路径
set PATHS[0]=C:\Python38\python.exe
set PATHS[1]=C:\Program Files\Python38\python.exe
set PATHS[2]=C:\Program Files (x86)\Python38\python.exe

for /L %%i in (0,1,2) do (
    call set "TEST_PATH=%%PATHS[%%i]%%"
    if exist "!TEST_PATH!" (
        "!TEST_PATH!" --version 2>nul | findstr "3.8" >nul
        if !errorlevel! equ 0 (
            set PYTHON38_FOUND=1
            set PYTHON38_PATH=!TEST_PATH!
            echo   找到 Python 3.8: !TEST_PATH!
            "!TEST_PATH!" --version
            goto :found_python
        )
    )
)

REM 检查 python3.8 命令
python3.8 --version >nul 2>&1
if %errorlevel% equ 0 (
    python3.8 --version | findstr "3.8" >nul
    if %errorlevel% equ 0 (
        set PYTHON38_FOUND=1
        set PYTHON38_PATH=python3.8
        echo   找到 Python 3.8: python3.8
        python3.8 --version
        goto :found_python
    )
)

:not_found
echo   [警告] 未找到 Python 3.8
echo.
echo 请先安装 Python 3.8.10：
echo   1. 访问: https://www.python.org/downloads/release/python-3810/
echo   2. 下载 Windows x86-64 executable installer
echo   3. 安装时勾选 'Add Python 3.8 to PATH'
echo   4. 安装完成后重新运行此脚本
echo.
echo 详细说明请查看: 安装Python38指南.md
echo.
pause
exit /b 1

:found_python
echo.
echo [2/6] 创建虚拟环境...
set VENV_PATH=.venv_win7

if exist "%VENV_PATH%" (
    echo   删除旧虚拟环境...
    rd /s /q "%VENV_PATH%"
)

echo   正在创建虚拟环境...
if "%PYTHON38_PATH%"=="py -3.8" (
    py -3.8 -m venv "%VENV_PATH%"
) else (
    "%PYTHON38_PATH%" -m venv "%VENV_PATH%"
)

if %errorlevel% neq 0 (
    echo   [错误] 创建虚拟环境失败
    pause
    exit /b 1
)

echo   虚拟环境创建成功
echo.

echo [3/6] 安装依赖包...
set VENV_PYTHON=%VENV_PATH%\Scripts\python.exe
set VENV_PIP=%VENV_PATH%\Scripts\pip.exe

if not exist "%VENV_PYTHON%" (
    echo   [错误] 虚拟环境 Python 不存在
    pause
    exit /b 1
)

echo   升级 pip...
"%VENV_PYTHON%" -m pip install --upgrade pip --quiet

echo   安装项目依赖...
"%VENV_PIP%" install -r requirements-win7.txt

if %errorlevel% neq 0 (
    echo   [错误] 依赖安装失败
    pause
    exit /b 1
)

echo   依赖安装成功
echo.

echo [4/6] 安装 PyInstaller...
"%VENV_PIP%" install pyinstaller==5.13.2

if %errorlevel% neq 0 (
    echo   [错误] PyInstaller 安装失败
    pause
    exit /b 1
)

echo   PyInstaller 安装成功
echo.

echo [5/6] 清理旧的打包文件...
if exist "dist" (
    rd /s /q "dist"
    echo   已删除 dist 目录
)
if exist "build" (
    rd /s /q "build"
    echo   已删除 build 目录
)
echo.

echo [6/6] 开始打包程序（这可能需要几分钟）...
set VENV_PYINSTALLER=%VENV_PATH%\Scripts\pyinstaller.exe

"%VENV_PYINSTALLER%" --clean --noconfirm app.spec

if %errorlevel% neq 0 (
    echo   [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo [完成] 整理打包文件...
if not exist "dist\中药划价系统\data" mkdir "dist\中药划价系统\data"

copy /y "使用说明.md" "dist\中药划价系统\" >nul 2>&1
copy /y "Windows7兼容性分析.md" "dist\中药划价系统\" >nul 2>&1
copy /y "Windows7部署指南.md" "dist\中药划价系统\" >nul 2>&1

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
echo 详细说明请查看: Windows7部署指南.md
echo.
pause

