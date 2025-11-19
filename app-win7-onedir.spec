# -*- mode: python ; coding: utf-8 -*-
# Windows 7 兼容版 - 精简目录模式（文件较少）

block_cipher = None

a = Analysis(
    ['run.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('templates', 'templates'),
        ('static', 'static'),
    ],
    hiddenimports=[
        'uvicorn.logging',
        'uvicorn.loops',
        'uvicorn.loops.auto',
        'uvicorn.protocols',
        'uvicorn.protocols.http',
        'uvicorn.protocols.http.auto',
        'uvicorn.protocols.websockets',
        'uvicorn.protocols.websockets.auto',
        'uvicorn.lifespan',
        'uvicorn.lifespan.on',
        'sqlalchemy.ext.baked',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # 排除不必要的模块，减少文件数量
    # 注意：不能排除 inspect、difflib 等标准库，PyInstaller 和依赖库需要它们
    excludes=[
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'PIL',
        'tkinter',
        'test',
        'unittest',
        'pydoc',
        'doctest',
        'pdb',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# 过滤掉不必要的文件
def filter_binaries(binaries):
    filtered = []
    exclude_patterns = [
        'api-ms-win',
        'ucrtbase',
    ]
    for name, path, typecode in binaries:
        # 排除 .dist-info 目录中的元数据文件
        if '.dist-info' in name.lower():
            continue
        # 排除其他不需要的文件
        if any(pattern in name.lower() for pattern in exclude_patterns):
            continue
        filtered.append((name, path, typecode))
    return filtered

# 应用过滤
a.binaries = filter_binaries(a.binaries)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='中药划价系统',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='中药划价系统',
)

