# Windows 7 兼容版 - 快速开始指南

## 📥 第一步：安装 Python 3.8

### 方法一：自动下载（推荐）

1. **打开浏览器，访问以下链接下载 Python 3.8.10：**
   ```
   https://www.python.org/ftp/python/3.8.10/python-3.8.10-amd64.exe
   ```

2. **运行安装程序：**
   - 双击下载的 `python-3.8.10-amd64.exe`
   - ✅ **重要：勾选 "Add Python 3.8 to PATH"**
   - 点击 "Install Now"
   - 等待安装完成

3. **验证安装：**
   - 打开新的命令提示符（CMD）或 PowerShell
   - 运行：`python --version`
   - 应该显示：`Python 3.8.10`

### 方法二：手动下载

1. 访问：https://www.python.org/downloads/release/python-3810/
2. 找到 "Files" 部分
3. 下载：**Windows x86-64 executable installer**
4. 按照方法一的步骤 2-3 完成安装

## 🚀 第二步：运行打包脚本

安装 Python 3.8 后，运行以下命令：

```batch
install-and-build-win7.bat
```

或者双击 `install-and-build-win7.bat` 文件。

脚本会自动：
1. ✅ 检测 Python 3.8
2. ✅ 创建虚拟环境
3. ✅ 安装所有依赖
4. ✅ 打包程序

## 📦 第三步：获取打包结果

打包完成后，程序位于：
```
dist\中药划价系统\
```

将此文件夹复制到 Windows 7 系统即可使用。

## ⚠️ 如果遇到问题

### 问题 1：提示"未找到 Python 3.8"

**解决：**
- 确认已安装 Python 3.8.10
- 确认安装时勾选了 "Add to PATH"
- 重启命令提示符/PowerShell
- 查看 `安装Python38指南.md` 获取详细帮助

### 问题 2：依赖安装失败

**解决：**
- 检查网络连接
- 尝试使用国内镜像：
  ```batch
  pip install -r requirements-win7.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```

### 问题 3：打包失败

**解决：**
- 检查是否有杀毒软件拦截
- 确认磁盘空间充足
- 查看错误信息，根据提示解决

## 📚 更多帮助

- **Python 安装详细指南**：查看 `安装Python38指南.md`
- **Windows 7 部署指南**：查看 `Windows7部署指南.md`
- **兼容性分析**：查看 `Windows7兼容性分析.md`

## ✅ 检查清单

在开始之前，请确认：

- [ ] 已下载 Python 3.8.10 安装程序
- [ ] 已安装 Python 3.8.10 并添加到 PATH
- [ ] 可以运行 `python --version` 看到 Python 3.8.10
- [ ] 有足够的磁盘空间（至少 500MB）
- [ ] 网络连接正常（用于下载依赖包）

---

**提示**：如果您的系统已经有 Python 3.8，可以直接运行 `install-and-build-win7.bat` 开始打包。

