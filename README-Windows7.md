# Windows 7 支持说明

## 📋 快速总结

**当前问题**：项目当前使用 Python 3.12 打包，**不支持 Windows 7**。

**解决方案**：需要使用 Python 3.8 重新打包，以支持 Windows 7。

## 🎯 解决方案

### 对于最终用户

如果您需要在 Windows 7 上运行程序：

1. **获取 Windows 7 兼容版**
   - 请向开发者索取使用 Python 3.8 打包的版本
   - 或按照下面的"开发者指南"自行打包

2. **安装运行时库**（必需）
   - 下载并安装 [Visual C++ Redistributable 2015-2022](https://aka.ms/vs/17/release/vc_redist.x64.exe)
   - 如果仍有问题，安装 [KB2999226 更新](https://support.microsoft.com/zh-cn/kb/2999226)

3. **运行程序**
   - 双击 `中药划价系统.exe` 即可

详细步骤请查看：**[Windows7部署指南.md](Windows7部署指南.md)**

### 对于开发者

如果您需要为 Windows 7 打包程序：

#### 1. 安装 Python 3.8

```bash
# 下载 Python 3.8.10
# https://www.python.org/downloads/release/python-3810/
```

#### 2. 创建虚拟环境

```bash
python -m venv .venv_win7
.venv_win7\Scripts\activate
```

#### 3. 安装依赖

```bash
pip install -r requirements-win7.txt
pip install pyinstaller==5.13.2
```

#### 4. 打包程序

```bash
build-win7.bat
```

详细说明请查看：**[Windows7兼容性分析.md](Windows7兼容性分析.md)**

## 📚 相关文档

| 文档 | 说明 | 适用对象 |
|------|------|---------|
| [Windows7兼容性分析.md](Windows7兼容性分析.md) | 详细的技术分析和问题诊断 | 开发者 |
| [Windows7部署指南.md](Windows7部署指南.md) | 完整的安装和部署步骤 | 最终用户 |
| [requirements-win7.txt](requirements-win7.txt) | Windows 7 兼容的依赖版本 | 开发者 |
| [build-win7.bat](build-win7.bat) | Windows 7 打包脚本 | 开发者 |

## ⚠️ 重要提示

1. **Python 版本限制**
   - Windows 7 仅支持到 Python 3.8
   - Python 3.9+ 不支持 Windows 7
   - 当前标准版使用 Python 3.12，无法在 Windows 7 上运行

2. **运行时库要求**
   - 必须安装 Visual C++ Redistributable
   - 建议安装 Windows 更新 KB2999226

3. **系统要求**
   - Windows 7 SP1（64位推荐）
   - 至少 2GB RAM
   - 100MB 可用磁盘空间

## 🔍 问题诊断

如果程序无法在 Windows 7 上运行：

1. **检查 Python 版本**
   - 查看 `_internal/python312.dll` → 这是 Python 3.12，不支持 Windows 7
   - 需要 `python38.dll` 或 `python39.dll`

2. **检查运行时库**
   - 确认已安装 Visual C++ Redistributable
   - 检查系统更新是否完整

3. **查看错误信息**
   - 查看控制台窗口的错误提示
   - 参考 [Windows7兼容性分析.md](Windows7兼容性分析.md) 中的常见问题

## 📞 获取帮助

- 查看 [Windows7部署指南.md](Windows7部署指南.md) 中的"常见问题排查"章节
- 查看 [Windows7兼容性分析.md](Windows7兼容性分析.md) 中的"常见问题"章节
- 检查程序控制台窗口的错误信息

## ✅ 检查清单

在 Windows 7 上部署前，请确认：

- [ ] 系统是 Windows 7 SP1
- [ ] 已安装 Visual C++ Redistributable 2015-2022
- [ ] 已安装 Windows 更新 KB2999226（如需要）
- [ ] 使用的是 Windows 7 兼容版程序（Python 3.8 打包）
- [ ] 程序文件夹有写入权限
- [ ] 防火墙允许 8000 端口

---

**最后更新**：2024年

