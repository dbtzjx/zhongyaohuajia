@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   单文件模式打包 - 包含数据库文件
echo ========================================
echo.
echo 此模式将把所有内容打包到一个 exe 文件中
echo 包括数据库文件（如果存在）
echo.
echo 这可能需要几分钟，请耐心等待...
echo.

if exist "dist" rd /s /q "dist"
if exist "build" rd /s /q "build"

REM 检查数据库文件是否存在
if exist "data\clinic.db" (
    echo [信息] 找到数据库文件，将打包到 exe 中
) else (
    echo [提示] 数据库文件不存在，程序首次运行时会创建空数据库
)

echo.
echo 开始打包...
.venv_win7\Scripts\pyinstaller.exe --clean --noconfirm app-win7-onefile.spec

if %errorlevel% neq 0 (
    echo.
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo [完成] 整理文件...
if not exist "dist\data" mkdir "dist\data"

copy /y "使用说明.md" "dist\" >nul 2>&1
copy /y "Windows7部署指南.md" "dist\" >nul 2>&1

echo.
echo ========================================
echo   打包完成！
echo ========================================
echo.
echo 程序位置: dist\
echo 主程序: 中药划价系统.exe
echo.
echo 单文件模式特点：
echo   - 只有一个 exe 文件（包含所有依赖和数据库）
echo   - 文件大小约 25-30 MB
echo   - 启动时会解压到临时目录
echo   - 首次启动可能需要 2-5 秒
echo   - 数据库文件会复制到程序目录的 data 文件夹
echo.
echo 此版本已针对 Windows 7 优化
echo.
pause

