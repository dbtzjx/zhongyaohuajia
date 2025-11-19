# Git 安装指南

## 方法一：官方安装程序（推荐）

### 步骤 1：下载 Git
访问 Git 官方网站下载页面：
- **中文页面**: https://git-scm.com/download/win
- **直接下载**: https://github.com/git-for-windows/git/releases/latest
  - 下载 `Git-x.x.x-64-bit.exe`（64位系统）

### 步骤 2：安装 Git
1. 双击下载的安装程序
2. 按照安装向导进行安装
3. **重要选项**：
   - ✅ 选择 "Git from the command line and also from 3rd-party software"
   - ✅ 选择 "Use the OpenSSL library"
   - ✅ 选择 "Checkout Windows-style, commit Unix-style line endings"
   - ✅ 选择 "Use Windows' default console window"
4. 完成安装

### 步骤 3：验证安装
打开新的 PowerShell 或命令提示符，运行：
```bash
git --version
```
应该显示 Git 版本号，例如：`git version 2.42.0`

## 方法二：使用 winget（Windows 包管理器）

如果您的系统已安装 winget，可以运行：

```powershell
winget install --id Git.Git -e --source winget
```

## 方法三：使用 Chocolatey

如果您的系统已安装 Chocolatey，可以运行：

```powershell
choco install git
```

## 安装后配置

### 配置用户信息（首次使用需要）

```bash
git config --global user.name "您的姓名"
git config --global user.email "您的邮箱"
```

### 验证配置

```bash
git config --list
```

## 快速开始

安装完成后，可以使用以下命令提交代码：

```bash
# 进入项目目录
cd D:\project\code\zhongyaohuajia

# 添加文件
git add .

# 提交
git commit -m "feat: 支持 Windows 7 系统，打包为单文件版本"

# 如果需要推送到远程仓库
git push
```

## 下载链接

- **Git 官方下载**: https://git-scm.com/download/win
- **GitHub Releases**: https://github.com/git-for-windows/git/releases/latest

## 系统要求

- Windows 7 及以上版本
- 约 200 MB 磁盘空间

---

**提示**: 安装完成后，需要重新打开 PowerShell 或命令提示符才能使用 Git 命令。


