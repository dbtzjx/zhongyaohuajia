# Windows 7 兼容性分析报告

## 当前状态

### 问题诊断

1. **Python 版本不兼容** ⚠️
   - 当前打包使用：**Python 3.12**
   - 证据：`dist/中药划价系统/_internal/python312.dll` 和 `cp312-win_amd64.pyd` 文件
   - **Python 3.12 不支持 Windows 7**
   - 最后支持 Windows 7 的 Python 版本：**Python 3.8**（Python 3.9 部分支持，但 3.8 最稳定）

2. **依赖库版本可能不兼容**
   - 当前依赖版本基于 Python 3.12 环境
   - 需要降级到 Python 3.8 兼容版本

3. **运行时库依赖**
   - `VCRUNTIME140.dll` - Windows 7 需要安装 Visual C++ Redistributable 2015-2022
   - `libcrypto-3.dll`, `libssl-3.dll` - OpenSSL 3.x，Windows 7 可能不支持

## 解决方案

### 方案一：使用 Python 3.8 重新打包（推荐）

#### 步骤 1：安装 Python 3.8
```bash
# 下载 Python 3.8.10（最后支持 Windows 7 的稳定版本）
# 从 https://www.python.org/downloads/release/python-3810/ 下载
# 安装时选择 "Add Python to PATH"
```

#### 步骤 2：创建虚拟环境
```bash
python3.8 -m venv .venv_win7
.venv_win7\Scripts\activate
```

#### 步骤 3：安装兼容的依赖
```bash
pip install -r requirements-win7.txt
```

#### 步骤 4：重新打包
```bash
build-win7.bat
```

### 方案二：使用 Python 3.9（备选）

Python 3.9 在 Windows 7 上可能可以运行，但需要：
- Windows 7 SP1
- 安装所有 Windows 更新
- 可能需要额外的系统补丁

## 依赖版本调整

### 主要依赖兼容性

| 依赖 | 当前版本 | Python 3.8 兼容版本 | 说明 |
|------|---------|-------------------|------|
| FastAPI | 0.110.0 | 0.104.1 | 需要降级 |
| uvicorn | 0.23.2 | 0.23.2 | 兼容 |
| SQLAlchemy | 2.0.23 | 2.0.23 | 兼容（需要 Python 3.8+） |
| Jinja2 | 3.1.2 | 3.1.2 | 兼容 |
| pydantic | 2.6.4 | 2.5.0 | 需要降级 |
| httpx | 0.27.2 | 0.25.0 | 需要降级 |

### 注意事项

1. **SQLAlchemy 2.0** 需要 Python 3.8+，所以 Python 3.8 可以使用
2. **pydantic 2.x** 需要 Python 3.8+，但 2.6.4 可能有问题，建议使用 2.5.0
3. **FastAPI** 需要与 pydantic 版本匹配

## Windows 7 系统要求

### 最低要求
- Windows 7 SP1（Service Pack 1）
- 64位系统（推荐）
- 至少 2GB RAM
- 100MB 可用磁盘空间

### 必需的运行时库
1. **Visual C++ Redistributable 2015-2022**
   - 下载：https://aka.ms/vs/17/release/vc_redist.x64.exe
   - 必须安装，否则程序无法启动

2. **Windows 更新**
   - 建议安装所有重要更新
   - 特别是 KB2999226（Universal C Runtime）

## 测试清单

在 Windows 7 上测试时，请验证：

- [ ] 程序可以正常启动
- [ ] 浏览器可以访问 http://127.0.0.1:8000
- [ ] 数据库可以正常创建和读写
- [ ] 所有功能页面可以正常访问
- [ ] 药材导入/导出功能正常
- [ ] 处方创建和保存正常
- [ ] 统计功能正常
- [ ] 备份功能正常

## 常见问题

### Q1: 程序启动时提示缺少 DLL
**A:** 安装 Visual C++ Redistributable 2015-2022

### Q2: 提示 "api-ms-win-crt-runtime-l1-1-0.dll 缺失"
**A:** 安装 Windows 更新 KB2999226，或安装 Visual C++ Redistributable

### Q3: 程序启动后立即退出
**A:** 
1. 检查控制台错误信息
2. 确认 Python 版本是 3.8
3. 检查防火墙是否阻止了 8000 端口

### Q4: 浏览器无法连接
**A:**
1. 检查程序是否正常启动（查看控制台）
2. 手动访问 http://127.0.0.1:8000
3. 检查是否有其他程序占用 8000 端口

## 迁移步骤总结

1. ✅ 创建 `requirements-win7.txt`（Python 3.8 兼容版本）
2. ✅ 创建 `build-win7.bat`（使用 Python 3.8 环境打包）
3. ⬜ 在 Python 3.8 环境中重新打包
4. ⬜ 在 Windows 7 系统上测试
5. ⬜ 更新使用说明文档

## 参考链接

- Python 3.8.10 下载：https://www.python.org/downloads/release/python-3810/
- Visual C++ Redistributable：https://aka.ms/vs/17/release/vc_redist.x64.exe
- Windows 7 更新 KB2999226：https://support.microsoft.com/zh-cn/kb/2999226

