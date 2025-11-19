# Python 3.8 安装指南

## 快速安装步骤

### 方法一：官方安装程序（推荐）

1. **下载 Python 3.8.10**
   - 访问：https://www.python.org/downloads/release/python-3810/
   - 找到 "Files" 部分
   - 下载：**Windows x86-64 executable installer**（64位系统）
     - 文件名类似：`python-3.8.10-amd64.exe`

2. **运行安装程序**
   - 双击下载的 `.exe` 文件
   - **重要**：勾选 **"Add Python 3.8 to PATH"**
   - 选择 "Install Now" 或 "Customize installation"
   - 等待安装完成

3. **验证安装**
   - 打开命令提示符（CMD）或 PowerShell
   - 运行：`python --version` 或 `py -3.8 --version`
   - 应该显示：`Python 3.8.10`

### 方法二：使用 py launcher（如果已安装）

如果您已经安装了 Python Launcher（通常随其他 Python 版本一起安装）：

```bash
# 下载 Python 3.8.10 安装程序并安装
# 安装时可以不添加到 PATH，使用 py launcher 调用
py -3.8 --version  # 验证安装
```

## 安装后验证

打开 PowerShell 或 CMD，运行：

```bash
# 方法 1：直接调用
python --version

# 方法 2：使用 py launcher
py -3.8 --version

# 方法 3：完整路径（如果知道安装位置）
C:\Python38\python.exe --version
```

如果显示 `Python 3.8.10`，说明安装成功。

## 常见问题

### Q1: 安装时忘记勾选 "Add to PATH"

**解决方案**：
1. 手动添加到 PATH：
   - 右键"此电脑" → "属性" → "高级系统设置" → "环境变量"
   - 在"系统变量"中找到 `Path`，点击"编辑"
   - 添加 Python 安装目录（如 `C:\Python38`）和 Scripts 目录（如 `C:\Python38\Scripts`）

2. 或使用 py launcher：
   - 使用 `py -3.8` 代替 `python`

### Q2: 提示 "Python was not found"

**解决方案**：
1. 确认 Python 3.8 已正确安装
2. 检查 PATH 环境变量
3. 重启命令提示符/PowerShell
4. 使用完整路径调用 Python

### Q3: 已安装其他 Python 版本

**解决方案**：
- Python 3.8 可以与其他版本共存
- 使用 `py -3.8` 明确指定使用 Python 3.8
- 或在虚拟环境中使用 Python 3.8

## 安装完成后

安装完成后，运行打包脚本：

```powershell
# PowerShell
.\install-and-build-win7.ps1

# 或使用批处理文件
.\build-win7.bat
```

## 下载链接

- **Python 3.8.10 官方下载**：https://www.python.org/downloads/release/python-3810/
- **直接下载 64位安装程序**：https://www.python.org/ftp/python/3.8.10/python-3.8.10-amd64.exe

## 系统要求

- Windows 7 SP1 或更高版本
- 64位系统（推荐）
- 至少 100MB 可用磁盘空间

