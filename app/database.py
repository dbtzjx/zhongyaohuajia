from __future__ import annotations

import os
import shutil
import sys
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


# 获取数据目录
DATA_DIR = Path(os.environ.get("APP_DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "clinic.db"

# 如果是打包后的程序，从资源中复制数据库文件（如果存在）
if getattr(sys, 'frozen', False):
    # 打包后的程序
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller 临时目录
        bundle_dir = Path(sys._MEIPASS)
        bundled_db = bundle_dir / "data" / "clinic.db"
        # 如果打包的数据库文件存在，且目标位置没有数据库，则复制
        # 这样首次运行时会使用打包的数据库
        if bundled_db.exists():
            if not DB_PATH.exists():
                # 首次运行：复制打包的数据库到目标位置
                DATA_DIR.mkdir(parents=True, exist_ok=True)
                shutil.copy2(bundled_db, DB_PATH)
            # 如果目标位置已有数据库，则使用现有的（不覆盖）

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

# check_same_thread False is needed for SQLite when using it with FastAPI (multi-threaded)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@contextmanager
def session_scope():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

