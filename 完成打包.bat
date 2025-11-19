@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   完成打包（后台运行）
echo ========================================
echo.
echo 正在后台打包程序，这可能需要几分钟...
echo 请勿关闭此窗口，打包完成后会自动显示结果
echo.

start /wait .venv_win7\Scripts\pyinstaller.exe --clean --noconfirm app.spec

if %errorlevel% neq 0 (
    echo.
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo [完成] 打包成功！
echo.
echo 正在整理文件...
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
pause

