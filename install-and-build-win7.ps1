# Windows 7 兼容版 - 自动安装和打包脚本
# PowerShell 脚本

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "中药划价系统 - Windows 7 兼容版打包工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Python 3.8 是否已安装
Write-Host "[1/6] 检查 Python 3.8 安装..." -ForegroundColor Yellow

$python38Found = $false
$python38Path = $null

# 检查常见的 Python 3.8 安装路径
$possiblePaths = @(
    "C:\Python38\python.exe",
    "C:\Program Files\Python38\python.exe",
    "C:\Program Files (x86)\Python38\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python38\python.exe",
    "$env:APPDATA\Python\Python38\python.exe"
)

foreach ($path in $possiblePaths) {
    if (Test-Path $path) {
        $version = & $path --version 2>&1
        if ($version -match "3\.8") {
            $python38Found = $true
            $python38Path = $path
            Write-Host "  找到 Python 3.8: $path" -ForegroundColor Green
            Write-Host "  版本: $version" -ForegroundColor Green
            break
        }
    }
}

# 检查 PATH 中的 Python
if (-not $python38Found) {
    try {
        $py38 = Get-Command python3.8 -ErrorAction SilentlyContinue
        if ($py38) {
            $version = & python3.8 --version 2>&1
            if ($version -match "3\.8") {
                $python38Found = $true
                $python38Path = "python3.8"
                Write-Host "  找到 Python 3.8: python3.8" -ForegroundColor Green
            }
        }
    } catch {}
}

# 检查 py launcher
if (-not $python38Found) {
    try {
        $version = & py -3.8 --version 2>&1
        if ($version -match "3\.8") {
            $python38Found = $true
            $python38Path = "py -3.8"
            Write-Host "  找到 Python 3.8: py -3.8" -ForegroundColor Green
        }
    } catch {}
}

if (-not $python38Found) {
    Write-Host "  [警告] 未找到 Python 3.8" -ForegroundColor Red
    Write-Host ""
    Write-Host "请先安装 Python 3.8.10：" -ForegroundColor Yellow
    Write-Host "  1. 访问: https://www.python.org/downloads/release/python-3810/" -ForegroundColor Cyan
    Write-Host "  2. 下载 Windows x86-64 executable installer" -ForegroundColor Cyan
    Write-Host "  3. 安装时勾选 'Add Python 3.8 to PATH'" -ForegroundColor Cyan
    Write-Host "  4. 安装完成后重新运行此脚本" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "或者，如果您已安装 Python 3.8 但未添加到 PATH，" -ForegroundColor Yellow
    Write-Host "请手动指定 Python 3.8 的路径。" -ForegroundColor Yellow
    Write-Host ""
    
    $manualPath = Read-Host "请输入 Python 3.8 的完整路径（留空退出）"
    if ($manualPath -and (Test-Path $manualPath)) {
        $version = & $manualPath --version 2>&1
        if ($version -match "3\.8") {
            $python38Found = $true
            $python38Path = $manualPath
            Write-Host "  使用手动指定的路径: $manualPath" -ForegroundColor Green
        } else {
            Write-Host "  错误: 指定的路径不是 Python 3.8" -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "  退出脚本" -ForegroundColor Yellow
        exit 1
    }
}

Write-Host ""

# 创建虚拟环境
Write-Host "[2/6] 创建虚拟环境..." -ForegroundColor Yellow
$venvPath = ".venv_win7"

if (Test-Path $venvPath) {
    Write-Host "  虚拟环境已存在，删除旧环境..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force $venvPath
}

Write-Host "  正在创建虚拟环境..." -ForegroundColor Yellow
if ($python38Path -match "py -3.8") {
    & py -3.8 -m venv $venvPath
} else {
    & $python38Path -m venv $venvPath
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "  错误: 创建虚拟环境失败" -ForegroundColor Red
    exit 1
}

Write-Host "  虚拟环境创建成功" -ForegroundColor Green
Write-Host ""

# 激活虚拟环境并安装依赖
Write-Host "[3/6] 安装依赖包..." -ForegroundColor Yellow

$venvPython = Join-Path $venvPath "Scripts\python.exe"
$venvPip = Join-Path $venvPath "Scripts\pip.exe"

if (-not (Test-Path $venvPython)) {
    Write-Host "  错误: 虚拟环境 Python 不存在" -ForegroundColor Red
    exit 1
}

Write-Host "  升级 pip..." -ForegroundColor Yellow
& $venvPython -m pip install --upgrade pip --quiet

Write-Host "  安装项目依赖..." -ForegroundColor Yellow
& $venvPip install -r requirements-win7.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "  错误: 依赖安装失败" -ForegroundColor Red
    exit 1
}

Write-Host "  依赖安装成功" -ForegroundColor Green
Write-Host ""

# 安装 PyInstaller
Write-Host "[4/6] 安装 PyInstaller..." -ForegroundColor Yellow
& $venvPip install pyinstaller==5.13.2

if ($LASTEXITCODE -ne 0) {
    Write-Host "  错误: PyInstaller 安装失败" -ForegroundColor Red
    exit 1
}

Write-Host "  PyInstaller 安装成功" -ForegroundColor Green
Write-Host ""

# 清理旧的打包文件
Write-Host "[5/6] 清理旧的打包文件..." -ForegroundColor Yellow
if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
    Write-Host "  已删除 dist 目录" -ForegroundColor Green
}
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
    Write-Host "  已删除 build 目录" -ForegroundColor Green
}
Write-Host ""

# 打包程序
Write-Host "[6/6] 开始打包程序（这可能需要几分钟）..." -ForegroundColor Yellow
$venvPyInstaller = Join-Path $venvPath "Scripts\pyinstaller.exe"

& $venvPyInstaller --clean --noconfirm app.spec

if ($LASTEXITCODE -ne 0) {
    Write-Host "  错误: 打包失败" -ForegroundColor Red
    exit 1
}

Write-Host ""

# 创建数据目录和复制文件
Write-Host "[完成] 整理打包文件..." -ForegroundColor Yellow
$distDataPath = "dist\中药划价系统\data"
if (-not (Test-Path $distDataPath)) {
    New-Item -ItemType Directory -Path $distDataPath -Force | Out-Null
}

Copy-Item -Path "使用说明.md" -Destination "dist\中药划价系统\" -Force -ErrorAction SilentlyContinue
Copy-Item -Path "Windows7兼容性分析.md" -Destination "dist\中药划价系统\" -Force -ErrorAction SilentlyContinue
Copy-Item -Path "Windows7部署指南.md" -Destination "dist\中药划价系统\" -Force -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "打包完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "程序位置: dist\中药划价系统\" -ForegroundColor Cyan
Write-Host "主程序: 中药划价系统.exe" -ForegroundColor Cyan
Write-Host ""
Write-Host "此版本已针对 Windows 7 优化" -ForegroundColor Yellow
Write-Host "请确保目标系统已安装：" -ForegroundColor Yellow
Write-Host "  - Visual C++ Redistributable 2015-2022" -ForegroundColor Yellow
Write-Host "  - Windows 7 SP1 及重要更新" -ForegroundColor Yellow
Write-Host ""
Write-Host "详细说明请查看: Windows7部署指南.md" -ForegroundColor Cyan
Write-Host ""

