"""
中药划价系统启动器
用于打包成独立可执行程序
"""
import os
import sys
import webbrowser
from pathlib import Path
from threading import Timer

# 添加当前目录到 Python 路径
if getattr(sys, 'frozen', False):
    # 如果是打包后的程序
    application_path = Path(sys.executable).parent
    # PyInstaller 将文件打包到 _internal 目录
    if hasattr(sys, '_MEIPASS'):
        bundle_dir = Path(sys._MEIPASS)
    else:
        bundle_dir = application_path
else:
    # 如果是开发环境
    application_path = Path(__file__).parent
    bundle_dir = application_path

os.chdir(application_path)
sys.path.insert(0, str(application_path))

# 设置模板和静态文件路径
os.environ['TEMPLATES_DIR'] = str(bundle_dir / 'templates')
os.environ['STATIC_DIR'] = str(bundle_dir / 'static')


def open_browser():
    """在浏览器中打开应用"""
    webbrowser.open('http://127.0.0.1:8000')


def main():
    """启动应用"""
    import uvicorn
    from app.main import app
    
    print("=" * 60)
    print("中药划价系统")
    print("=" * 60)
    print("正在启动服务器...")
    print("服务器地址: http://127.0.0.1:8000")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    # 3秒后自动打开浏览器
    Timer(3, open_browser).start()
    
    # 启动服务器
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n服务器已停止")
    except Exception as e:
        print(f"\n错误: {e}")
        input("\n按回车键退出...")
