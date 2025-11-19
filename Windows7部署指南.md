# Windows 7 部署指南

## 快速开始

### 方式一：使用已打包的程序（推荐）

如果您已经获得了针对 Windows 7 打包的程序：

1. **解压程序包**
   - 将 `中药划价系统` 文件夹解压到任意位置（如 `C:\中药划价系统`）

2. **安装运行时库**（必需）
   - 下载并安装 [Visual C++ Redistributable 2015-2022](https://aka.ms/vs/17/release/vc_redist.x64.exe)
   - 如果提示缺少 `api-ms-win-crt-runtime-l1-1-0.dll`，请安装 [KB2999226 更新](https://support.microsoft.com/zh-cn/kb/2999226)

3. **运行程序**
   - 双击 `中药划价系统.exe`
   - 等待程序启动（控制台窗口会显示启动信息）
   - 浏览器会自动打开系统页面

### 方式二：从源码打包（开发者）

如果您需要自己打包：

#### 前置要求

1. **安装 Python 3.8.10**
   - 下载地址：https://www.python.org/downloads/release/python-3810/
   - 安装时勾选 "Add Python to PATH"
   - **重要**：必须使用 Python 3.8，Python 3.9+ 不支持 Windows 7

2. **创建虚拟环境**
   ```batch
   python -m venv .venv_win7
   .venv_win7\Scripts\activate
   ```

3. **安装依赖**
   ```batch
   pip install -r requirements-win7.txt
   pip install pyinstaller==5.13.2
   ```

4. **打包程序**
   ```batch
   build-win7.bat
   ```

5. **测试打包结果**
   - 在 Windows 7 系统上测试运行
   - 验证所有功能是否正常

## 系统要求

### 最低配置
- **操作系统**：Windows 7 SP1（64位）
- **内存**：2GB RAM
- **磁盘空间**：100MB
- **浏览器**：IE 11 或 Chrome/Firefox/Edge（推荐）

### 必需的运行时库

1. **Visual C++ Redistributable 2015-2022**
   - 下载：https://aka.ms/vs/17/release/vc_redist.x64.exe
   - 这是程序运行的基础，必须安装

2. **Windows 更新**
   - 确保 Windows 7 已安装 SP1
   - 建议安装所有重要更新
   - 特别是 KB2999226（Universal C Runtime）

## 安装步骤详解

### 步骤 1：检查系统版本

1. 右键点击"计算机" → "属性"
2. 确认系统版本为 **Windows 7 Service Pack 1**
3. 确认系统类型为 **64位操作系统**

### 步骤 2：安装运行时库

1. 下载 Visual C++ Redistributable：
   - 64位系统：https://aka.ms/vs/17/release/vc_redist.x64.exe
   - 32位系统：https://aka.ms/vs/17/release/vc_redist.x86.exe

2. 运行安装程序，按照提示完成安装

3. 如果安装后仍有问题，安装 KB2999226：
   - 访问：https://support.microsoft.com/zh-cn/kb/2999226
   - 下载并安装对应版本的更新

### 步骤 3：部署程序

1. 将 `中药划价系统` 文件夹复制到目标位置
   - 建议路径：`C:\Program Files\中药划价系统` 或 `D:\中药划价系统`
   - 避免放在需要管理员权限的目录

2. 确保文件夹结构完整：
   ```
   中药划价系统/
   ├── 中药划价系统.exe
   ├── 启动.bat
   ├── 使用说明.md
   ├── data/              （首次运行自动创建）
   └── _internal/         （不要删除）
   ```

### 步骤 4：首次运行

1. 双击 `中药划价系统.exe`
2. 如果杀毒软件提示，选择"允许"或"信任"
3. 等待控制台窗口显示启动信息
4. 浏览器会自动打开系统页面
5. 如果浏览器未自动打开，手动访问：http://127.0.0.1:8000

## 常见问题排查

### 问题 1：程序无法启动

**症状**：双击 exe 文件后没有任何反应，或立即退出

**解决方案**：
1. 检查是否安装了 Visual C++ Redistributable
2. 右键 exe 文件 → "以管理员身份运行"
3. 检查杀毒软件是否拦截
4. 查看是否有错误日志文件

### 问题 2：提示缺少 DLL 文件

**症状**：提示 "api-ms-win-crt-runtime-l1-1-0.dll 缺失" 或类似错误

**解决方案**：
1. 安装 KB2999226 更新
2. 重新安装 Visual C++ Redistributable
3. 运行 Windows Update 安装所有重要更新

### 问题 3：浏览器无法连接

**症状**：浏览器显示"无法访问此网站"或连接超时

**解决方案**：
1. 检查程序是否正常启动（查看控制台窗口）
2. 确认控制台显示 "Uvicorn running on http://127.0.0.1:8000"
3. 检查防火墙是否阻止了 8000 端口
4. 尝试手动访问 http://127.0.0.1:8000
5. 检查是否有其他程序占用 8000 端口

### 问题 4：数据库错误

**症状**：提示数据库文件无法创建或访问

**解决方案**：
1. 检查程序文件夹是否有写入权限
2. 确保 `data` 文件夹存在且可写
3. 尝试以管理员身份运行程序
4. 检查磁盘空间是否充足

### 问题 5：程序运行缓慢

**症状**：程序启动或操作响应慢

**解决方案**：
1. 关闭不必要的后台程序
2. 检查系统资源使用情况
3. 确保有足够的可用内存（建议 4GB+）
4. 检查磁盘是否有足够的可用空间

## 数据备份

### 备份位置
- 数据库文件：`data/clinic.db`
- 备份文件：`data/backups/YYYYMMDD_HHMMSS/clinic.db`

### 备份方法

1. **手动备份**
   - 复制整个 `data` 文件夹到安全位置
   - 建议定期备份（如每周一次）

2. **使用系统备份功能**
   - 在系统设置中，点击"立即备份"
   - 备份文件会保存在 `data/backups/` 目录

3. **恢复备份**
   - 停止程序运行
   - 将备份的 `clinic.db` 文件复制到 `data/` 目录
   - 重新启动程序

## 卸载程序

1. 停止程序运行（在控制台按 Ctrl+C）
2. 备份 `data` 文件夹（如果需要保留数据）
3. 删除程序文件夹
4. （可选）卸载 Visual C++ Redistributable（如果其他程序不需要）

## 技术支持

如果遇到问题：

1. 查看控制台窗口的错误信息
2. 检查 `Windows7兼容性分析.md` 中的常见问题
3. 确认系统满足最低要求
4. 检查运行时库是否正确安装

## 版本说明

- **Windows 7 兼容版**：使用 Python 3.8 打包，支持 Windows 7 SP1
- **标准版**：使用 Python 3.12 打包，仅支持 Windows 10/11

请根据您的系统选择合适的版本。

