@echo off
chcp 65001 >nul
echo ========================================
echo 中药划价系统 - 打包程序
echo ========================================
echo.

echo [1/4] 清理旧的打包文件...
if exist "dist" rd /s /q "dist"
if exist "build" rd /s /q "build"

echo [2/4] 开始打包程序（这可能需要几分钟）...
.\.venv\Scripts\pyinstaller.exe --clean --noconfirm app.spec

if %errorlevel% neq 0 (
    echo.
    echo 打包失败！
    pause
    exit /b 1
)

echo [3/4] 创建数据目录...
if not exist "dist\中药划价系统\data" mkdir "dist\中药划价系统\data"

echo [4/4] 复制使用说明...
copy /y "使用说明.md" "dist\中药划价系统\" >nul

echo.
echo ========================================
echo 打包完成！
echo ========================================
echo.
echo 程序位置: dist\中药划价系统\
echo 主程序: 中药划价系统.exe
echo 或使用: 启动.bat
echo.
echo 您可以将整个 "中药划价系统" 文件夹复制到其他 Windows 电脑使用
echo 无需安装 Python 或其他依赖
echo.
pause
