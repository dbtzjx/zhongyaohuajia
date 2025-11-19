@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   精简打包 - Windows 7 兼容版
echo ========================================
echo.
echo 请选择打包模式：
echo.
echo [1] 单文件模式（推荐）- 只有一个 exe 文件，最精简
echo [2] 精简目录模式 - 减少文件数量，但仍是目录结构
echo [3] 取消
echo.
set /p choice=请输入选项 (1/2/3): 

if "%choice%"=="1" goto onefile
if "%choice%"=="2" goto onedir
if "%choice%"=="3" goto cancel
goto invalid

:onefile
echo.
echo 正在使用单文件模式打包...
echo 这将生成一个单独的 exe 文件（较大，但文件最少）
echo.
if exist "dist" rd /s /q "dist"
if exist "build" rd /s /q "build"
.venv_win7\Scripts\pyinstaller.exe --clean --noconfirm app-win7-onefile.spec
goto finish

:onedir
echo.
echo 正在使用精简目录模式打包...
echo 这将生成较少的文件（排除不必要的元数据）
echo.
if exist "dist" rd /s /q "dist"
if exist "build" rd /s /q "build"
.venv_win7\Scripts\pyinstaller.exe --clean --noconfirm app-win7-onedir.spec
goto finish

:invalid
echo.
echo 无效选项，请重新运行脚本
pause
exit /b 1

:cancel
echo.
echo 已取消
exit /b 0

:finish
if %errorlevel% neq 0 (
    echo.
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo [完成] 整理文件...
if not exist "dist\中药划价系统\data" mkdir "dist\中药划价系统\data"

copy /y "使用说明.md" "dist\中药划价系统\" >nul 2>&1
copy /y "Windows7部署指南.md" "dist\中药划价系统\" >nul 2>&1

echo.
echo ========================================
echo   打包完成！
echo ========================================
echo.
echo 程序位置: dist\中药划价系统\
echo.
if "%choice%"=="1" (
    echo 模式: 单文件模式
    echo 主程序: 中药划价系统.exe（包含所有依赖）
) else (
    echo 模式: 精简目录模式
    echo 主程序: 中药划价系统.exe
)
echo.
pause

